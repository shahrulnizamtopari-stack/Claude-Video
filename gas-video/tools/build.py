#!/usr/bin/env python3
"""Build index.html + compositions/*.html for gas-video ("Paip Gas Jiran"), MERAH BIRU look
+ region map with gas pipelines + real photos (Wikimedia Commons, user's screenshot). Builder pattern from ecrl-video.
Beat times come from the transcript with T("phrase").
"""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                               os.path.join(ROOT, "assets", "voiceover.mp3")], capture_output=True, text=True).stdout)
TOTAL = round(VO_LEN + 2.4, 2)
def exists(p): return os.path.exists(os.path.join(ROOT, p))

# ------------------------------------------------------------------ transcript + word lookup
words = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
words = words.get("words", words) if isinstance(words, dict) else words
RAW0 = [dict(text=w["text"].strip(), start=w["start"], end=w["end"]) for w in words if w["text"].strip()]
FIX = {"pipe.": "paip.", "pipe": "paip", "pipe,": "paip,", "Senyak.": "Senyap.", "dibatam,": "di Batam,", "bintan": "Bintan",
       "sumatera": "Sumatera", "keseberang": "ke seberang", "tambak.": "Tambak.", "95": "95", "menyindir.": "menyindir:",
       "ini?": "ni?", "Mungkin.": "Mungkin."}
RAW = []
for w in RAW0:
    RAW.append(dict(text=FIX.get(w["text"], w["text"]), start=w["start"], end=w["end"]))
for k, w in enumerate(RAW):
    if k > 0 and re.search(r"[.?!:]$", RAW[k - 1]["text"]): w["text"] = w["text"][:1].upper() + w["text"][1:]
RAW[0]["text"] = "95"
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
TOK = [norm(w["text"]) for w in RAW]
def T(phrase, after=0.0, end=False):
    ps = [norm(p) for p in phrase.split()]
    for i in range(len(TOK) - len(ps) + 1):
        if RAW[i]["start"] + 1e-6 < after: continue
        if all(TOK[i + k].startswith(p) for k, p in enumerate(ps)):
            return RAW[i + len(ps) - 1]["end"] if end else RAW[i]["start"]
    raise SystemExit(f"phrase not found: {phrase!r} after {after}")

C_PETA = T("indonesia kurangkan") - 0.1
C_TUDUH = T("tak cukup") - 0.1
C_KECIL = T("tapi ini") - 0.1
C_PULIH = T("18 hari") - 0.1
C_SINDIR = T("seorang") - 0.1
C_SIAPA = T("sakit") - 0.1
C_MY = T("malaysia pun") - 0.1
C_KUASA = T("jadi bila") - 0.1
C_END = T("kau rasa") - 0.1
CUTS = [0.0, C_PETA, C_TUDUH, C_KECIL, C_PULIH, C_SINDIR, C_SIAPA, C_MY, C_KUASA, C_END, TOTAL]
IDS = ["hook", "peta", "tuduh", "kecil", "pulih", "sindir", "siapa", "malaysia", "kuasa", "komen"]
SCENES = [(i, round(CUTS[k], 3), round(CUTS[k + 1] - CUTS[k], 3)) for k, i in enumerate(IDS)]
ST = {sid: st for sid, st, _ in SCENES}
def L(sid, t): return round(max(0.02, t - ST[sid]), 3)

BLUE, BLUE2, RED, INK, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
NAVY = "#1d2948"
MAP = json.load(open(os.path.join(ROOT, "assets", "geo", "map.json")))
POI = MAP["poi"]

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
#root .ph { position:absolute; overflow:hidden; border-radius:32px; border:2px solid rgba(255,255,255,.12); box-shadow:0 24px 70px rgba(0,0,0,.55); background:#070a14; }
#root .ph img, #root .ph video { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; filter:grayscale(1) sepia(1) hue-rotate(185deg) saturate(1.7) brightness(.62) contrast(1.12); }
#root .ph .tint { position:absolute; inset:0; background:linear-gradient(180deg,rgba(3,4,7,0) 45%,rgba(3,4,7,.75)); }
#root .ph .cr { position:absolute; left:24px; bottom:20px; font:700 20px "Inter"; line-height:1; letter-spacing:2px; color:rgba(238,240,255,.7); }
#root .ph .tag { position:absolute; left:24px; top:24px; font:900 22px "Inter"; line-height:1; letter-spacing:4px; color:#fff; padding:12px 18px; border-radius:40px; background:rgba(229,72,77,.92); }
#root .ph .tag i { display:inline-block; width:10px; height:10px; border-radius:50%; background:#fff; margin-right:10px; vertical-align:1px; }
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
def fade(sel, t, d=.3, to=1):
    return f'tl.fromTo("{sel}",{{opacity:0}},{{opacity:{to},duration:{d}}},{t});\n'
def hide(sel): return f'tl.set("{sel}",{{opacity:0}},0);'

def photo(pid, src, x, y, w, h, credit="", tag="", pos="50% 50%", video=False):
    media = (f'<video id="{pid}-v" class="clip" src="{src}" muted playsinline style="object-position:{pos}"></video>' if video
             else f'<img src="{src}" style="object-position:{pos}"/>')
    return (f'<div class="ph" id="{pid}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
            f'<div id="{pid}-m" style="position:absolute;inset:0">{media}</div><div class="tint"></div>'
            + (f'<div class="tag"><i></i>{tag}</div>' if tag else '') + (f'<div class="cr">{credit}</div>' if credit else '') + '</div>')
def kenburns(pid, d, s0=1.0, s1=1.12, x1=0):
    return f'tl.fromTo("#{pid}-m",{{scale:{s0},x:0}},{{scale:{s1},x:{x1},duration:{d:.2f},ease:"none"}},0);\n'

# ------------------------------------------------------------------ map
def map_svg(pfx, x, y, w, view=None, hot="id", pipes=("natuna", "sumatra"), pipe_lit=True, extra=""):
    vb = view or (0, 0, MAP["w"], MAP["h"]); h = w * vb[3] / vb[2]; sc = vb[2] / w
    fills = {"th": ("#0c1226", .12), "bn": ("#0c1226", .12), "my": ("#0c1226", .16), "id": ("#0c1226", .16)}
    sh = ""
    for k, (f, a) in fills.items():
        if not MAP["shapes"].get(k): continue
        sh += f'<path id="{pfx}-{k}" d="{MAP["shapes"][k]}" fill="{f}" stroke="rgba(255,255,255,{a})" stroke-width="{1.6*sc:.2f}"/>'
    sh += (f'<path id="{pfx}-sg" d="{MAP["shapes"]["sg"]}" fill="#fff" stroke="#fff" stroke-width="{2*sc:.2f}" '
           f'style="filter:drop-shadow(0 0 {10*sc:.1f}px #fff)"/>')
    pp = ""
    for p in pipes:
        d = MAP["pipes"][p]
        pp += (f'<path d="{d}" fill="none" stroke="rgba(91,140,255,.18)" stroke-width="{9*sc:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
               f'<path id="{pfx}-p-{p}" d="{d}" fill="none" stroke="{BLUE2}" stroke-width="{7*sc:.2f}" stroke-linecap="round" stroke-linejoin="round" '
               f'pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="{0 if pipe_lit else 1.1}" style="filter:drop-shadow(0 0 {9*sc:.1f}px {BLUE})"/>'
               f'<path id="{pfx}-f-{p}" d="{d}" fill="none" stroke="#fff" stroke-width="{3.2*sc:.2f}" stroke-linecap="round" '
               f'stroke-dasharray="{6*sc:.1f} {26*sc:.1f}" opacity=".9"/>')
    rings = "".join(f'<circle id="{pfx}-ring{k}" cx="0" cy="0" r="{18*sc:.1f}" fill="none" stroke="{RED}" stroke-width="{3*sc:.1f}" '
                    f'style="transform-box:fill-box;transform-origin:center" opacity="0"/>' for k in range(3))
    svg = (f'<svg id="{pfx}-svg" style="position:absolute;left:{x}px;top:{y}px;overflow:hidden;border-radius:30px" width="{w}" height="{h:.0f}" '
           f'viewBox="{" ".join(f"{v:.1f}" for v in vb)}">{sh}{pp}{extra}<g>{rings}</g></svg>')
    def at(pid):
        px, py = POI[pid]; return x + (px - vb[0]) / sc, y + (py - vb[1]) / sc
    return svg, at, sc
def flow_js(pfx, pipes, d, speed=1.0):
    return "".join(f'tl.fromTo("#{pfx}-f-{p}",{{strokeDashoffset:0}},{{strokeDashoffset:{-160*speed:.0f},duration:{d:.2f},ease:"none"}},0);\n' for p in pipes)
def label(lid, text, px, py, side="right", col=INK, size=30):
    pos = f"left:{px + 26:.0f}px" if side == "right" else f"right:{1080 - px + 26:.0f}px"
    return f'<div class="mlab" id="{lid}" style="{pos};top:{py - size/2:.0f}px;color:{col};font-size:{size}px">{text}</div>'
def dot(did, px, py, col="#fff", r=12):
    return (f'<div id="{did}" style="position:absolute;left:{px - r:.0f}px;top:{py - r:.0f}px;width:{2*r}px;height:{2*r}px;border-radius:50%;'
            f'background:{col};box-shadow:0 0 0 5px rgba(229,72,77,.35),0 0 24px {col}"></div>')

def flag(kind, w=120):
    h = w * 2 / 3
    if kind == "sg":
        return (f'<svg width="{w}" height="{h:.0f}" viewBox="0 0 30 20"><rect width="30" height="10" fill="{RED}"/><rect y="10" width="30" height="10" fill="#fff"/>'
                f'<circle cx="7" cy="5" r="3.4" fill="#fff"/><circle cx="8.4" cy="5" r="3.2" fill="{RED}"/>'
                + "".join(f'<circle cx="{10.2 + 1.6*__import__("math").cos(a):.2f}" cy="{5 + 1.6*__import__("math").sin(a):.2f}" r=".55" fill="#fff"/>'
                          for a in [(-90 + 72 * i) * 3.14159 / 180 for i in range(5)]) + '</svg>')
    return f'<svg width="{w}" height="{h:.0f}" viewBox="0 0 30 20"><rect width="30" height="10" fill="{RED}"/><rect y="10" width="30" height="10" fill="#fff"/></svg>'

IMG = {k: f"assets/img/{k}.jpg" for k in ("jurong", "senoko", "causeway", "batam", "ships")}
def img(k, fallback="jurong"):
    return IMG[k] if exists(IMG[k]) else IMG[fallback]
HAS_EH = exists("assets/img/earthhour.mp4")

S = {}

# ------------------------------------------------------------------ 01 HOOK: 95% electricity from gas (frame 0 = thumbnail)
t_dat = T("datang"); t_gas0 = T("gas"); t_24 = T("24"); t_jiran = T("jiran"); t_perl = T("perlahankan")
S["hook"] = dict(css=r"""
#hk-n { top:560px; font:900 300px "Inter"; line-height:1; letter-spacing:-12px; text-shadow:0 0 90px rgba(47,107,255,.6),0 10px 40px rgba(0,0,0,.7); }
#hk-n small { font-size:150px; letter-spacing:-4px; color:#5b8cff; }
#hk-sub { top:880px; font:900 64px "Inter"; line-height:1.05; letter-spacing:1px; text-shadow:0 6px 30px rgba(0,0,0,.9); }
#hk-sub b { color:#5b8cff; }
#hk-date { top:1040px; }
#hk-cut { top:1150px; }
""", html='<div class="kick">SINGAPURA · TENAGA</div>'
    + photo("hk-ph", "assets/img/st_refinery.jpg", 0, 380, 1080, 1040, "ST PHOTO: KUA CHEE SIONG", "", "55% 50%")
    + '<div class="c" id="hk-n"><span id="hk-v">95</span><small>%</small></div>'
    '<div class="c" id="hk-sub">ELEKTRIK SINGAPURA<br><b>DARIPADA GAS</b></div>'
    '<div class="c" id="hk-date"><span class="pill pw" style="font-size:36px;padding:20px 40px">24 OKTOBER 2026</span></div>'
    '<div class="c" id="hk-cut"><span class="pill pr" style="font-size:42px;padding:24px 50px">JIRAN PERLAHANKAN PAIP</span></div>',
js=kenburns("hk-ph", C_PETA, 1.0, 1.14, -30)
   + 'tl.set("#hk-ph",{opacity:.75},0);\n'
   + 'tl.fromTo("#hk-n",{scale:1},{scale:1.07,duration:.14,yoyo:true,repeat:1},0.2);\n'
   + f'tl.fromTo("#hk-sub b",{{color:"#5b8cff"}},{{color:"#ffffff",duration:.15,yoyo:true,repeat:1}},{t_gas0:.2f});\n'
   + hide("#hk-date") + pop("#hk-date", L("hook", t_24), 1.6, .3)
   + f'tl.to("#hk-n,#hk-sub",{{y:-60,duration:.35,ease:"power2.out"}},{L("hook", t_24):.2f});\n'
   + f'tl.to("#hk-ph",{{opacity:.45,duration:.6}},{L("hook", t_jiran):.2f});\n'
   + hide("#hk-cut") + stamp("#hk-cut", L("hook", t_perl), -3)
   + f'tl.to("#hk-v",{{color:"#e5484d",duration:.3}},{L("hook", t_perl):.2f});\n')

# ------------------------------------------------------------------ 02 PETA: Indonesia cuts piped gas; Batam, Bintan, Sumatera first
t_kur = T("kurangkan"); t_alas = T("alasannya"); t_rak = T("rakyat"); t_bat = T("dibatam"); t_bin = T("bintan"); t_sum = T("sumatera")
t_dulu = T("dulu")
VB = (150, 110, 760, 900)
pm, pat, psc = map_svg("pm", 90, 380, 900, view=VB)
sgx, sgy = pat("sg"); bx, by = pat("batam"); bnx, bny = pat("bintan"); sx_, sy_ = pat("sumatera"); nx, ny = pat("wnatuna"); gx, gy = pat("grissik")
S["peta"] = dict(css=r"""
#pm-note { position:absolute; right:110px; top:400px; font:700 22px "Inter"; letter-spacing:3px; color:#5b6582; }
#pm-p { top:1250px; }
""", html='<div class="kick">PAIP GAS INDONESIA → SINGAPURA</div>' + pm
    + label("pm-lsg", "SINGAPURA", sgx, sgy - 34, "left", INK, 32)
    + label("pm-lnat", "NATUNA BARAT", nx, ny, "left", DIM, 26) + label("pm-lgr", "SUMATERA SELATAN", gx, gy, "right", DIM, 26)
    + dot("pm-db", bx, by, RED) + label("pm-lb", "BATAM", bx, by + 4, "right", RED, 32)
    + dot("pm-dbn", bnx, bny + 40, RED) + label("pm-lbn", "BINTAN", bnx, bny + 44, "right", RED, 32)
    + dot("pm-ds", sx_, sy_, RED) + label("pm-ls", "SUMATERA", sx_, sy_, "right", RED, 34)
    + '<div id="pm-note">LALUAN PAIP: ANGGARAN</div>'
    + '<div class="c" id="pm-p"><span class="pill pr" style="font-size:36px;padding:22px 44px">RAKYAT SENDIRI DULU</span></div>',
js=rise("#pm-svg", 0.0, 50, .45) + flow_js("pm", ("natuna", "sumatra"), C_TUDUH - C_PETA, 1.0)
   + f'tl.fromTo("#pm-id",{{fill:"#0c1226"}},{{fill:"#3a1420",duration:.5}},{L("peta", t_kur):.2f});\n'
   + "".join(f'tl.to("#pm-p-{p}",{{stroke:"{RED}",strokeWidth:{3*psc:.2f},duration:.6}},{L("peta", t_kur) + .1:.2f});\n'
             f'tl.to("#pm-f-{p}",{{opacity:.25,duration:.6}},{L("peta", t_kur) + .1:.2f});\n' for p in ("natuna", "sumatra"))
   + hide("#pm-lsg") + pop("#pm-lsg", .3, 1.4, .3)
   + hide("#pm-lnat") + fade("#pm-lnat", .5) + hide("#pm-lgr") + fade("#pm-lgr", .6)
   + hide("#pm-note") + fade("#pm-note", .8)
   + hide("#pm-db") + pop("#pm-db", L("peta", t_bat), 2.4, .3) + hide("#pm-lb") + pop("#pm-lb", L("peta", t_bat), 1.5, .3)
   + hide("#pm-dbn") + pop("#pm-dbn", L("peta", t_bin), 2.4, .3) + hide("#pm-lbn") + pop("#pm-lbn", L("peta", t_bin), 1.5, .3)
   + hide("#pm-ds") + pop("#pm-ds", L("peta", t_sum), 2.4, .3) + hide("#pm-ls") + pop("#pm-ls", L("peta", t_sum), 1.5, .3)
   + hide("#pm-p") + stamp("#pm-p", L("peta", t_dulu) - .2, -3)
   + f'tl.to("#pm-svg",{{scale:1.05,duration:{C_TUDUH - C_PETA:.2f},ease:"none",transformOrigin:"45% 50%"}},0);\n')

# ------------------------------------------------------------------ 03 TUDUH: minister accuses Singapore of reselling, no proof, Singapore denies
t_men = T("menteri"); t_tuduh = T("tuduh"); t_jual = T("jual semula"); t_tanpa = T("tanpa bukti"); t_naf = T("nafikan")
S["tuduh"] = dict(css=r"""
#td-who { top:410px; }
#td-card { left:70px; top:500px; width:940px; height:420px; border-color:rgba(229,72,77,.45); }
#td-src { position:absolute; left:120px; top:548px; font:900 26px "Inter"; letter-spacing:5px; color:#8a93ad; }
#td-src i { display:inline-block; width:12px; height:12px; border-radius:50%; background:#e5484d; margin-right:12px; vertical-align:2px; }
#td-h { position:absolute; left:120px; top:606px; width:840px; font:900 66px "Inter"; line-height:1.08; letter-spacing:-1px; }
#td-hl { position:relative; display:inline-block; }
#td-sw { position:absolute; left:-8px; right:-8px; top:6px; bottom:0; background:#e5484d; transform-origin:0 50%; z-index:-1; border-radius:8px; }
#td-hl span { position:relative; }
#td-st { position:absolute; left:230px; top:980px; padding:18px 34px; border:8px solid #e5484d; border-radius:20px; font:900 76px "Inter"; line-height:1; letter-spacing:5px; color:#e5484d; background:rgba(14,18,32,.75); box-shadow:0 0 50px rgba(229,72,77,.5); }
#td-naf { top:1200px; }
""", html='<div class="kick">MENTERI TENAGA INDONESIA</div>'
    '<div class="c" id="td-who"><span class="pill pr" style="font-size:30px;padding:16px 32px">TUDUH SINGAPURA</span></div>'
    '<div class="glass" id="td-card"></div><div id="td-src"><i></i>THE STAR · 30 OKT 2026</div>'
    '<div id="td-h">Indonesia minister accuses Singapore of <span id="td-hl"><div id="td-sw"></div><span>reselling LNG</span></span></div>'
    '<div id="td-st">TANPA BUKTI</div>'
    '<div class="c" id="td-naf"><span class="pill pb" style="font-size:40px;padding:24px 48px">SINGAPURA NAFIKAN</span></div>',
js=hide("#td-who") + pop("#td-who", L("tuduh", t_tuduh), 1.5, .3)
   + rise("#td-card", L("tuduh", t_men) - .3, 60, .4) + hide("#td-src") + fade("#td-src", L("tuduh", t_men))
   + hide("#td-h") + rise("#td-h", L("tuduh", t_men) + .1, 30, .4)
   + f'tl.fromTo("#td-sw",{{scaleX:0}},{{scaleX:1,duration:.45,ease:"power2.out"}},{L("tuduh", t_jual):.2f});\n'
   + hide("#td-st") + stamp("#td-st", L("tuduh", t_tanpa), -6)
   + hide("#td-naf") + pop("#td-naf", L("tuduh", t_naf), 1.5, .3))

# ------------------------------------------------------------------ 04 KECIL: under 2%, lights never went out
t_men2 = T("menurut"); t_dip = T("dipotong"); t_kur2 = T("kurang", after=C_KECIL); t_2 = T("2"); t_lampu = T("lampu"); t_padam = T("padam")
S["kecil"] = dict(css=r"""
#kc-who { top:400px; }
#kc-n { top:470px; font:900 240px "Inter"; line-height:1; letter-spacing:-9px; text-shadow:0 0 80px rgba(47,107,255,.5); }
#kc-n small { font-size:120px; color:#5b8cff; letter-spacing:-3px; }
#kc-bar { position:absolute; left:110px; top:760px; width:860px; height:44px; border-radius:22px; background:#2f6bff; box-shadow:0 0 40px rgba(47,107,255,.45); overflow:hidden; }
#kc-cut { position:absolute; right:0; top:0; width:2%; height:100%; background:#e5484d; box-shadow:0 0 24px #e5484d; }
#kc-l1 { position:absolute; left:110px; top:824px; } #kc-l2 { position:absolute; right:110px; top:824px; color:#e5484d; }
""", html='<div class="kick">YANG ORANG TAK CERITA</div>'
    '<div class="c" id="kc-who"><span class="lbl">MENURUT SINGAPURA</span></div>'
    '<div class="c" id="kc-n">&lt;<span id="kc-v">0</span><small>%</small></div>'
    '<div id="kc-bar"><div id="kc-cut"></div></div><div id="kc-l1" class="lbl">PERMINTAAN GAS HARIAN</div><div id="kc-l2" class="lbl">DIPOTONG</div>'
    + photo("kc-ph", img("ships", "jurong") if not HAS_EH else "assets/img/earthhour.mp4", 90, 900, 900, 420,
            "FOTO: JACKLEE / WIKIMEDIA, CC BY-SA 3.0", "LAMPU TAK PADAM", "50% 60%", video=HAS_EH),
js=hide("#kc-who") + fade("#kc-who", L("kecil", t_men2))
   + hide("#kc-n") + pop("#kc-n", L("kecil", t_dip), 1.4, .3) + count_js("#kc-v", 0, 2, L("kecil", t_kur2), max(.5, t_2 - t_kur2 + .2), "Math.round(v)")
   + hide("#kc-bar") + f'tl.fromTo("#kc-bar",{{opacity:0,scaleX:.2}},{{opacity:1,scaleX:1,duration:.5,ease:"power3.out",transformOrigin:"0 50%"}},{L("kecil", t_dip):.2f});\n'
   + f'tl.fromTo("#kc-cut",{{opacity:0}},{{opacity:1,duration:.12,yoyo:true,repeat:3}},{L("kecil", t_2):.2f});\n'
   + hide("#kc-l1") + fade("#kc-l1", L("kecil", t_dip) + .3) + hide("#kc-l2") + fade("#kc-l2", L("kecil", t_2) + .1)
   + hide("#kc-ph") + rise("#kc-ph", L("kecil", t_lampu) - .25, 80, .4) + kenburns("kc-ph", C_PULIH - C_KECIL, 1.08, 1.0, 0)
   + f'tl.fromTo("#kc-ph",{{boxShadow:"0 0 0 rgba(47,107,255,0)"}},{{boxShadow:"0 0 80px rgba(47,107,255,.6)",duration:.4}},{L("kecil", t_padam):.2f});\n')

# ------------------------------------------------------------------ 05 PULIH: 18 days later, 12 Nov, fully restored, quietly
t_18 = T("18 hari"); t_12 = T("12 november"); t_dib = T("dibuka"); t_pen = T("penuh"); t_sen = T("senyap"); t_sid = T("tanpa sidang")
cells = ""
for k in range(18):
    r, c = divmod(k, 6)
    cells += f'<div class="cell" id="pl-c{k}" style="left:{110 + c * 147}px;top:{430 + r * 120}px"></div>'
S["pulih"] = dict(css=r"""
#root .cell { position:absolute; width:127px; height:100px; border-radius:18px; background:rgba(14,18,32,.82); border:2px solid rgba(255,255,255,.09); }
#pl-n { top:810px; color:#e5484d; text-shadow:0 0 80px rgba(229,72,77,.5); }
#pl-nh { position:absolute; left:640px; top:900px; font:900 66px "Inter"; line-height:1; letter-spacing:4px; color:#e5484d; }
#pl-a { position:absolute; left:110px; top:390px; font:900 24px "Inter"; letter-spacing:4px; color:#8a93ad; line-height:1; }
#pl-b { position:absolute; right:110px; top:390px; font:900 24px "Inter"; letter-spacing:4px; color:#8a93ad; line-height:1; }
#pl-ok { top:1050px; }
#pl-mute { position:absolute; left:440px; top:1170px; width:200px; height:200px; overflow:visible; }
#pl-ms { top:1390px; display:none; }
""", html='<div class="kick">LAPAN BELAS HARI</div><div id="pl-a">24 OKT</div><div id="pl-b">12 NOV</div>' + cells
    + '<div class="c big" id="pl-n" style="width:620px;text-align:right">0</div><div id="pl-nh">HARI</div>'
    '<div class="c" id="pl-ok"><span class="pill pb" style="font-size:40px;padding:24px 48px">12 NOV · PULIH PENUH</span></div>'
    f'<svg id="pl-mute" viewBox="0 0 100 100"><path d="M14 38h18l22-18v60L32 62H14z" fill="#eef0ff"/>'
    f'<path id="pl-mx" d="M66 36l24 28M90 36L66 64" stroke="{RED}" stroke-width="9" stroke-linecap="round"/></svg>',
js=hide("#pl-a") + fade("#pl-a", .1) + hide("#pl-b") + fade("#pl-b", .1)
   + "".join(f'tl.fromTo("#pl-c{k}",{{background:"rgba(14,18,32,.82)",scale:1}},{{background:"#e5484d",scale:1,duration:.08}},{L("pulih", t_18) + k * .055:.3f});\n' for k in range(18))
   + "".join(hide(f"#pl-c{k}") + f'tl.fromTo("#pl-c{k}",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.25}},{.05 + k * .015:.3f});\n' for k in range(18))
   + hide("#pl-n") + fade("#pl-n", L("pulih", t_18), .15) + count_js("#pl-n", 0, 18, L("pulih", t_18), 18 * .055, "Math.round(v)", "none")
   + hide("#pl-nh") + fade("#pl-nh", L("pulih", t_18) + .2)
   + "".join(f'tl.to("#pl-c{k}",{{background:"#2f6bff",duration:.06}},{L("pulih", t_dib) + (17 - k) * .03:.3f});\n' for k in range(18))
   + f'tl.to("#pl-n,#pl-nh",{{color:"#5b8cff",duration:.3}},{L("pulih", t_dib):.2f});\n'
   + hide("#pl-ok") + pop("#pl-ok", L("pulih", t_12), 1.5, .3)
   + f'tl.to("#pl-ok",{{scale:1.1,duration:.15,yoyo:true,repeat:1}},{L("pulih", t_pen):.2f});\n'
   + hide("#pl-mute") + pop("#pl-mute", L("pulih", t_sen), 1.6, .3)
   + f'tl.to("#pl-c0,#pl-c1,#pl-c2,#pl-c3,#pl-c4,#pl-c5,#pl-c6,#pl-c7,#pl-c8,#pl-c9,#pl-c10,#pl-c11,#pl-c12,#pl-c13,#pl-c14,#pl-c15,#pl-c16,#pl-c17,#pl-n,#pl-nh,#pl-ok",{{opacity:.35,duration:.4}},{L("pulih", t_sen):.2f});\n')

# ------------------------------------------------------------------ 06 SINDIR: Calvin Cheng's post (real screenshot) + Malay translation
t_bek = T("bekas"); t_ind2 = T("indonesia lebih"); t_duit = T("duit asing"); t_mur = T("murah"); t_rak2 = T("rakyatnya")
S["sindir"] = dict(css=r"""
#sd-shot { position:absolute; left:90px; top:390px; width:900px; height:467px; border-radius:28px; overflow:hidden; box-shadow:0 24px 70px rgba(0,0,0,.6),0 0 0 2px rgba(255,255,255,.2); }
#sd-shot img { width:100%; height:100%; object-fit:cover; }
#sd-hl { position:absolute; left:96px; top:506px; width:888px; height:104px; border:5px solid #e5484d; border-radius:14px; box-shadow:0 0 40px rgba(229,72,77,.6); }
#sd-card { left:90px; top:890px; width:900px; height:470px; }
#sd-q { position:absolute; left:130px; top:900px; font:900 150px "Inter"; color:#2f6bff; line-height:1; }
#sd-t { position:absolute; left:150px; top:990px; width:790px; font:900 56px "Inter"; line-height:1.1; letter-spacing:-1px; }
#sd-t .r { color:#e5484d; } #sd-t .b { color:#5b8cff; }
#sd-who { position:absolute; left:150px; top:1300px; }
""", html='<div class="kick">BEKAS AHLI PARLIMEN SINGAPURA</div>'
    '<div id="sd-shot"><img src="assets/img/cc_post.jpg"/></div><div id="sd-hl"></div>'
    '<div class="glass" id="sd-card"></div><div id="sd-q">“</div>'
    '<div id="sd-t">Indonesia lebih perlukan <span class="r">duit asing</span> daripada beri <span class="b">gas murah</span> kepada rakyatnya.</div>'
    '<div id="sd-who" class="lbl">CALVIN CHENG · FACEBOOK, 20 NOV</div>',
js=hide("#sd-shot") + rise("#sd-shot", .05, 70, .45)
   + f'tl.fromTo("#sd-shot",{{scale:1}},{{scale:1.03,duration:{C_SIAPA - C_SINDIR:.2f},ease:"none"}},.3);\n'
   + hide("#sd-hl") + pop("#sd-hl", L("sindir", t_bek), 1.08, .3)
   + hide("#sd-card") + rise("#sd-card", L("sindir", t_ind2) - .4, 60, .4) + hide("#sd-q") + pop("#sd-q", L("sindir", t_ind2) - .3, 1.4, .3)
   + hide("#sd-t") + rise("#sd-t", L("sindir", t_ind2) - .1, 24, .35)
   + f'tl.fromTo("#sd-t .r",{{scale:1}},{{scale:1.12,duration:.15,yoyo:true,repeat:1}},{L("sindir", t_duit):.2f});\n'
   + hide("#sd-who") + fade("#sd-who", L("sindir", t_rak2)))

# ------------------------------------------------------------------ 07 SIAPA: who depends on whom; contract ends 2028
t_sakit = T("sakit"); t_mung = T("mungkin"); t_soal = T("soalannya"); t_bergan = T("bergantung")
t_sgp = T("singapura perlukan"); t_gas3 = T("gas", after=t_sgp); t_idp = T("indonesia perlukan"); t_duit2 = T("duit", after=t_idp)
t_kon = T("kontrak"); t_tamat = T("tamat"); t_2028 = T("2028")
side = lambda sid, x, fl, name, need, col: (
    f'<div id="{sid}" style="position:absolute;left:{x}px;top:520px;width:430px;height:430px">'
    f'<div class="glass" style="inset:0;width:430px;height:430px;border-color:{col}88;box-shadow:0 0 70px {col}40"></div>'
    f'<div style="position:absolute;left:155px;top:50px;border-radius:12px;overflow:hidden;box-shadow:0 0 0 4px rgba(255,255,255,.2)">{flag(fl, 120)}</div>'
    f'<div style="position:absolute;left:0;right:0;top:168px;text-align:center;font:900 46px Inter;line-height:1;letter-spacing:2px">{name}</div>'
    f'<div style="position:absolute;left:0;right:0;top:232px;text-align:center" class="lbl">PERLUKAN</div>'
    f'<div id="{sid}-n" style="position:absolute;left:0;right:0;top:288px;text-align:center"><span class="pill" style="background:{col};font-size:52px;padding:22px 50px;box-shadow:0 0 50px {col}88">{need}</span></div></div>')
S["siapa"] = dict(css=r"""
#sp-sakit { top:440px; font:900 150px "Inter"; line-height:1; letter-spacing:-4px; }
#sp-mung { top:620px; font:900 70px "Inter"; line-height:1; color:#8a93ad; letter-spacing:2px; }
#sp-arr { position:absolute; left:470px; top:640px; width:140px; height:190px; overflow:visible; }
#sp-yr { top:1010px; font:900 210px "Inter"; line-height:1; letter-spacing:-7px; }
#sp-yp { top:1235px; }
""", html='<div class="kick" id="sp-k">SIAPA BERGANTUNG PADA SIAPA?</div>'
    '<div class="c" id="sp-sakit">SAKIT?</div><div class="c" id="sp-mung">MUNGKIN.</div>'
    + side("sp-sg", 60, "sg", "SINGAPURA", "GAS", BLUE) + side("sp-id", 590, "id", "INDONESIA", "DUIT", RED)
    + f'<svg id="sp-arr" viewBox="0 0 140 190"><path id="sp-a1" d="M128 50H18m0 0l22-18m-22 18l22 18" stroke="{BLUE2}" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
      f'<path id="sp-a2" d="M12 140h110m0 0l-22-18m22 18l-22 18" stroke="{RED}" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    '<div class="c" id="sp-yr"><span id="sp-yv">2026</span></div>'
    '<div class="c" id="sp-yp"><span class="pill pr" style="font-size:40px;padding:22px 46px">KONTRAK TAMAT</span></div>',
js=hide("#sp-k") + rise("#sp-k", L("siapa", t_soal), 14, .3)
   + 'tl.fromTo("#sp-sakit",{opacity:0,scale:1.5},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},.05);\n'
   + hide("#sp-mung") + fade("#sp-mung", L("siapa", t_mung))
   + f'tl.to("#sp-sakit,#sp-mung",{{opacity:0,y:-40,duration:.25}},{L("siapa", t_soal) + .3:.2f});\n'
   + hide("#sp-sg") + rise("#sp-sg", L("siapa", t_bergan) - .2, 60, .4) + hide("#sp-id") + rise("#sp-id", L("siapa", t_bergan), 60, .4)
   + hide("#sp-sg-n") + pop("#sp-sg-n", L("siapa", t_gas3) - .1, 1.6, .3) + hide("#sp-id-n") + pop("#sp-id-n", L("siapa", t_duit2) - .1, 1.6, .3)
   + hide("#sp-a1") + fade("#sp-a1", L("siapa", t_gas3)) + hide("#sp-a2") + fade("#sp-a2", L("siapa", t_duit2))
   + f'tl.to("#sp-sg,#sp-id",{{y:-120,scale:.86,duration:.4,ease:"power2.inOut"}},{L("siapa", t_kon) - .2:.2f});\n'
   + f'tl.to("#sp-arr",{{y:-120,scale:.86,duration:.4,ease:"power2.inOut"}},{L("siapa", t_kon) - .2:.2f});\n'
   + hide("#sp-yr") + fade("#sp-yr", L("siapa", t_kon), .2) + count_js("#sp-yv", 2026, 2028, L("siapa", t_kon), max(.6, t_2028 - t_kon + .3), "Math.round(v)")
   + f'tl.to("#sp-yv",{{color:"#e5484d",duration:.3}},{L("siapa", t_2028) + .2:.2f});\n'
   + hide("#sp-yp") + stamp("#sp-yp", L("siapa", t_tamat), -3))

# ------------------------------------------------------------------ 08 MALAYSIA: Malaysia also sends gas and water across the Causeway
t_my = T("malaysia pun"); t_hant = T("hantar"); t_gas4 = T("gas", after=t_hant); t_air = T("air"); t_tam = T("tambak")
VB2 = (300, 200, 260, 400)
water = (f'<path id="mm-w" d="M{POI["johor"][0] + 20:.1f} {POI["johor"][1] - 30:.1f} L{POI["johor"][0]:.1f} {POI["johor"][1]:.1f} L{POI["sg"][0] - 4:.1f} {POI["sg"][1] - 8:.1f}" '
         f'fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="4 5" style="filter:drop-shadow(0 0 4px #fff)"/>')
mm, mat, msc = map_svg("mm", 50, 390, 560, view=VB2, pipes=("malaysia",), pipe_lit=False, extra=water)
jx, jy = mat("johor"); kx, ky = mat("kerteh"); s2x, s2y = mat("sg")
S["malaysia"] = dict(css=r"""
#mm-pg { position:absolute; left:660px; top:430px; } #mm-pa { position:absolute; left:845px; top:430px; }
""", html='<div class="kick">MALAYSIA PULA?</div>' + mm
    + label("mm-lk", "KERTEH", kx, ky, "right", DIM, 26) + label("mm-lj", "JOHOR", jx - 10, jy - 40, "left", INK, 30)
    + label("mm-ls", "SINGAPURA", s2x + 20, s2y + 44, "left", INK, 30)
    + '<div id="mm-pg"><span class="pill pb" style="font-size:40px">GAS</span></div><div id="mm-pa"><span class="pill pw" style="font-size:40px">AIR</span></div>'
    + photo("mm-ph", img("causeway", "jurong"), 600, 560, 430, 700, "WIKIMEDIA COMMONS", "TAMBAK JOHOR", "40% 70%"),
js=rise("#mm-svg", 0, 50, .4) + flow_js("mm", ("malaysia",), C_KUASA - C_MY, .8)
   + f'tl.to("#mm-my",{{fill:"#16224a",stroke:"#5b8cff",duration:.4}},{L("malaysia", t_my):.2f});\n'
   + f'tl.to("#mm-p-malaysia",{{strokeDashoffset:0,duration:.6,ease:"power2.out"}},{L("malaysia", t_gas4) - .2:.2f});\n'
   + hide("#mm-w") + fade("#mm-w", L("malaysia", t_air) - .1)
   + hide("#mm-lk") + fade("#mm-lk", .3) + hide("#mm-lj") + fade("#mm-lj", .2) + hide("#mm-ls") + fade("#mm-ls", .2)
   + hide("#mm-pg") + pop("#mm-pg", L("malaysia", t_gas4), 1.6, .3) + hide("#mm-pa") + pop("#mm-pa", L("malaysia", t_air), 1.6, .3)
   + hide("#mm-ph") + rise("#mm-ph", L("malaysia", t_tam) - .5, 80, .4) + kenburns("mm-ph", C_KUASA - C_MY, 1.0, 1.1, 0))

# ------------------------------------------------------------------ 09 KUASA: whoever holds the pipe holds the power
t_bila = T("bila tiba"); t_rund = T("runding"); t_siapa5 = T("siapa pegang"); t_paip5 = T("paip", after=t_siapa5); t_dia = T("dia pegang"); t_kuasa = T("kuasa")
S["kuasa"] = dict(css=r"""
#ks-r { top:420px; }
#ks-1 { top:560px; font:900 96px "Inter"; line-height:1; letter-spacing:2px; }
#ks-2 { top:680px; font:900 220px "Inter"; line-height:1; letter-spacing:-6px; color:#5b8cff; text-shadow:0 0 80px rgba(47,107,255,.6); }
#ks-pipe { position:absolute; left:0; top:930px; width:1080px; height:60px; overflow:visible; }
#ks-3 { top:1030px; font:900 96px "Inter"; line-height:1; letter-spacing:2px; }
#ks-4 { top:1150px; font:900 220px "Inter"; line-height:1; letter-spacing:-6px; color:#e5484d; text-shadow:0 0 80px rgba(229,72,77,.6); }
""", html='<div class="kick">BILA RUNDING SEMULA…</div>'
    '<div class="c" id="ks-r"><span class="pill pw" style="font-size:30px;padding:16px 32px">KONTRAK TAMAT 2028</span></div>'
    '<div class="c" id="ks-1">SIAPA PEGANG</div><div class="c" id="ks-2">PAIP</div>'
    f'<svg id="ks-pipe" viewBox="0 0 1080 60"><path d="M60 30H1020" stroke="rgba(91,140,255,.2)" stroke-width="26" stroke-linecap="round"/>'
    f'<path id="ks-pl" d="M60 30H1020" stroke="{BLUE2}" stroke-width="18" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" style="filter:drop-shadow(0 0 14px {BLUE})"/>'
    f'<path id="ks-pf" d="M60 30H1020" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-dasharray="14 40" opacity="0"/></svg>'
    '<div class="c" id="ks-3">DIA PEGANG</div><div class="c" id="ks-4">KUASA</div>',
js=hide("#ks-r") + pop("#ks-r", L("kuasa", t_rund), 1.5, .3)
   + hide("#ks-1") + rise("#ks-1", L("kuasa", t_siapa5), 30, .3) + hide("#ks-2") + pop("#ks-2", L("kuasa", t_paip5), 1.5, .3)
   + f'tl.to("#ks-pl",{{strokeDashoffset:0,duration:.6,ease:"power2.out"}},{L("kuasa", t_paip5):.2f});\n'
   + f'tl.to("#ks-pf",{{opacity:1,duration:.2}},{L("kuasa", t_paip5) + .4:.2f});\n'
   + f'tl.fromTo("#ks-pf",{{strokeDashoffset:0}},{{strokeDashoffset:-540,duration:{C_END - C_KUASA:.2f},ease:"none"}},0);\n'
   + hide("#ks-3") + rise("#ks-3", L("kuasa", t_dia), 30, .3) + hide("#ks-4") + stamp("#ks-4", L("kuasa", t_kuasa), 0)
   + f'tl.to("#ks-pl",{{stroke:"#e5484d",duration:.3}},{L("kuasa", t_kuasa):.2f});\n')

# ------------------------------------------------------------------ 10 KOMEN (ending): A or B?
t_rasa = T("kau rasa"); t_men5 = T("menang")
S["komen"] = dict(css=r"""
#km-a .glass { border-color:rgba(91,140,255,.7); box-shadow:0 0 70px rgba(47,107,255,.3); }
#km-b .glass { border-color:rgba(229,72,77,.7); box-shadow:0 0 70px rgba(229,72,77,.3); }
#root .ab { position:absolute; left:110px; width:110px; height:110px; border-radius:50%; box-shadow:0 0 0 5px #fff; font:900 60px "Inter"; line-height:110px; text-align:center; }
#root .at { position:absolute; left:260px; font:900 64px "Inter"; line-height:1.05; letter-spacing:-1px; }
#root .af { position:absolute; right:110px; border-radius:10px; overflow:hidden; box-shadow:0 0 0 4px rgba(255,255,255,.2); }
#km-end { top:1250px; }
""", html='<div class="kick">KAU RASA SIAPA MENANG?</div>'
    f'<div id="km-a" style="position:absolute;inset:0"><div class="glass" style="left:60px;top:450px;width:960px;height:330px"></div>'
    f'<div class="ab" style="top:560px;background:{BLUE}">A</div><div class="at" style="top:545px">SINGAPURA<br><span style="color:#5b8cff;font-size:44px">PEGANG DUIT</span></div>'
    f'<div class="af" style="top:572px">{flag("sg", 130)}</div></div>'
    f'<div id="km-b" style="position:absolute;inset:0"><div class="glass" style="left:60px;top:830px;width:960px;height:330px"></div>'
    f'<div class="ab" style="top:940px;background:{RED}">B</div><div class="at" style="top:925px">INDONESIA<br><span style="color:#e5484d;font-size:44px">PEGANG PAIP</span></div>'
    f'<div class="af" style="top:952px">{flag("id", 130)}</div></div>'
    '<div class="c" id="km-end"><span class="pill pw" style="font-size:36px">A ATAU B? KOMEN ↓</span></div>',
js=hide("#km-a") + rise("#km-a", .1, 60, .4) + hide("#km-b") + rise("#km-b", .35, 60, .4)
   + hide("#km-end") + pop("#km-end", L("komen", t_men5), 1.5, .35)
   + f'tl.fromTo("#km-end",{{scale:1}},{{scale:1.07,duration:.45,yoyo:true,repeat:3,ease:"sine.inOut"}},{L("komen", t_men5) + .6:.2f});\n')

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
KEY_RED = {"perlahankan", "paip.", "kurangkan", "tuduh", "jual", "semula", "Tanpa", "bukti,", "dipotong", "duit", "asing", "Sakit?",
           "duit.", "tamat", "2028.", "kuasa.", "menang", "Senyap."}
KEY_BLUE = {"95", "peratus", "gas.", "24", "Oktober", "Batam,", "Bintan", "Sumatera", "nafikan.", "2", "peratus.", "padam", "pun.",
            "18", "12", "November,", "penuh", "murah", "Malaysia", "air", "Tambak.", "pegang"}
def color(w):
    t = w["text"]
    if t == "gas." and w["start"] > 50: return BLUE2
    if t in ("Tanpa",) and w["start"] > 30: return None
    if t == "pun." and w["start"] < 29: return None
    if t == "peratus." and w["start"] < 28: return None
    return RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("24", "Oktober"), ("12", "November,"), ("2", "peratus."), ("Ahli", "Parlimen"), ("duit", "asing"), ("gas", "murah"), ("jual", "semula"), ("18", "hari")}
def split_bal(ws):
    if ln(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(ln(ws[:k]), ln(ws[k:])) + (40 if (ws[k-1]["text"], ws[k]["text"]) in NOBREAK else 0) + (12 if ws[k]["text"].lower().strip(",.") in ("ini", "pun", "lagi", "je") else 0) + (8 if ws[k-1]["text"].lower() in ("di", "ke", "dan", "yang", "kat", "untuk", "daripada", "kepada", "pada", "ini") else 0))
    return split_bal(ws[:best]) + split_bal(ws[best:])
sents, cur = [], []
for j, w in enumerate(W_):
    cur.append(w); nxt = W_[j+1] if j + 1 < len(W_) else None
    if nxt is None or re.search(r"[.?!…:]$", w["text"]) or (nxt["start"] - w["end"] > 0.35):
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
# merge tiny groups into neighbours when they fit
mg = []
for g in groups:
    if mg and (ln(g) <= 8 or ln(mg[-1]) <= 8) and ln(mg[-1] + g) <= MAXC and g[0]["start"] - mg[-1][-1]["end"] < .6: mg[-1] = mg[-1] + g
    else: mg.append(g)
groups = mg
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
RED_ON = [(t_perl, .45), (C_PETA, .3), (C_TUDUH, .55), (C_KECIL, 0), (C_SINDIR, .35), (C_SIAPA, .15), (t_tamat, .5), (C_MY, 0), (t_kuasa, .55), (C_END, .3)]
red_js = "".join(f'tl.to("#b-red",{{opacity:{a},duration:.4}},{t:.2f});\n' for t, a in RED_ON)
# persistent status pill: (time, id)
CLK = [(0, "k0"), (t_perl, "k1"), (t_18, "k2"), (t_dib, "k3"), (t_tamat, "k4")]
CLK_TXT = {"k0": ("b", "ISU TENAGA"), "k1": ("r", "GAS DIPOTONG"), "k2": ("r", "18 HARI"), "k3": ("b", "PULIH 12 NOV"), "k4": ("r", "KONTRAK 2028")}
clk_html = "".join(f'<div class="clk {CLK_TXT[k][0]}" id="clk-{k}"><i></i>{CLK_TXT[k][1]}</div>' for _, k in CLK)
clk_js = "".join(f'tl.set("#clk-{k}",{{opacity:{1 if i == 0 else 0},scale:1}},0);\n' for i, (_, k) in enumerate(CLK))
for i in range(1, len(CLK)):
    t, k = CLK[i]; pk = CLK[i - 1][1]
    clk_js += (f'tl.to("#clk-{pk}",{{opacity:0,duration:.1}},{t:.2f});\n'
               f'tl.fromTo("#clk-{k}",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{t + .05:.2f});\n')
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
.clk {{ position:absolute; right:56px; top:220px; font:900 28px "Inter"; line-height:1; letter-spacing:2px; color:#fff; padding:14px 22px; border-radius:60px; z-index:12; white-space:nowrap; opacity:0; }}
.clk i {{ display:inline-block; width:12px; height:12px; border-radius:50%; margin-right:10px; vertical-align:2px; }}
.clk.b {{ background:rgba(47,107,255,.16); border:2px solid rgba(91,140,255,.65); }} .clk.b i {{ background:#5b8cff; }}
.clk.r {{ background:rgba(229,72,77,.18); border:2px solid rgba(229,72,77,.75); }} .clk.r i {{ background:#e5484d; }}
#captions {{ z-index:15; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bg" data-layout-ignore></div>
  <div id="grid" data-layout-ignore></div>
  <div class="blob" id="b-blue" data-layout-ignore></div>
  <div class="blob" id="b-red" data-layout-ignore></div>
  <div id="topbar"><i></i>GAS 2026 · ISU SEMASA</div>
  {clk_html}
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
{red_js}{clk_js}window.__timelines["main"] = tl;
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
