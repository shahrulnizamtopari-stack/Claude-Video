#!/usr/bin/env python3
"""Build index.html + compositions/*.html for padilla-video ("Paling Keji?"), MERAH BIRU look + Sabah/Tawi-Tawi map.
Builder pattern from siasatan-video/tools/build.py. Beat times come from the transcript with T("phrase")."""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                               os.path.join(ROOT, "assets", "voiceover.mp3")], capture_output=True, text=True).stdout)
TOTAL = round(VO_LEN + 3.0, 2)

# ------------------------------------------------------------------ transcript + word lookup
words = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
words = words.get("words", words) if isinstance(words, dict) else words
RAW0 = [dict(text=w["text"].strip(), start=w["start"], end=w["end"]) for w in words if w["text"].strip()]
MERGE = {("tawi", "tawi"): "Tawi-Tawi", ("punca", "nya"): "Puncanya"}
FIX = {"Senatur": "Senator", "senatur.": "senator.", "Dizember,": "Disember,", "lahat": "Lahad", "Padila": "Padilla",
       "match,": "Mac", "geser": "gesa", "sabah.": "Sabah.", "disebab,": "disebat.", "mengakusalah,": "mengaku salah.",
       "rifle": "raifal", "Takda": "Takde", "istihar": "isytihar", "Sabar": "Sabah", "apapun": "apa pun", "bahasa": "Bahasa",
       "seorang,": "seorang.", "Manila,": "Manila.", "ingat,": "ingat."}
RAW, i = [], 0
while i < len(RAW0):
    w = RAW0[i]; nx = RAW0[i + 1] if i + 1 < len(RAW0) else None
    key = (w["text"].lower().strip(",.?"), re.sub(r"[,.?!]", "", nx["text"].lower())) if nx else None
    if key in MERGE:
        tail = re.sub(r"^[^,.?!]*", "", nx["text"])
        RAW.append(dict(text=MERGE[key] + tail, start=w["start"], end=nx["end"])); i += 2; continue
    RAW.append(dict(text=FIX.get(w["text"], w["text"]), start=w["start"], end=w["end"])); i += 1
for k, w in enumerate(RAW):
    if w["text"] == "Filipina," and RAW[k-1]["text"] == "gesa": w["text"] = "Filipina"
    if w["text"] == "undang" and RAW[k+1]["text"] == "Malaysia.": w["text"] = "undang-undang"
    if k == 1 and w["text"] == "Senator": w["text"] = "senator"
    if w["text"] == "Melayu": w["text"] = "Melayu…"
    if w["text"] == "paling" and RAW[k+1]["text"] == "keji.": w["text"], RAW[k+1]["text"] = "“paling", "keji”."
    if w["text"] == "yang" and RAW[k+1]["text"] == "marah": w["text"], RAW[k+1]["text"] = "Yang", "marah,"
    if w["text"] == "tahun" and RAW[k+1]["text"] == "2013,": w["text"] = "Tahun"
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
TOK = [norm(w["text"]) for w in RAW]
def T(phrase, after=0.0, end=False):
    ps = [norm(p) for p in phrase.split()]
    for i in range(len(TOK) - len(ps) + 1):
        if RAW[i]["start"] + 1e-6 < after: continue
        if all(TOK[i + k].startswith(p) for k, p in enumerate(ps)):
            return RAW[i + len(ps) - 1]["end"] if end else RAW[i]["start"]
    raise SystemExit(f"phrase not found: {phrase!r} after {after}")

C_KES = T("puncanya") - 0.1
C_SEN = T("dalam bot") - 0.1
C_HUK = T("semua mengaku") - 0.1
C_POL = T("tawi-tawi kata") - 0.1
C_PAD = T("padilla kata") - 0.1
C_PER = T("jadi filipina") - 0.1
C_13 = T("tapi ingat") - 0.1
C_END = T("sabah bukan") - 0.1
CUTS = [0.0, C_KES, C_SEN, C_HUK, C_POL, C_PAD, C_PER, C_13, C_END, TOTAL]
IDS = ["hook", "kes", "senjata", "hukum", "polis", "padilla", "perang", "ingat", "sabah"]
SCENES = [(i, round(CUTS[k], 3), round(CUTS[k + 1] - CUTS[k], 3)) for k, i in enumerate(IDS)]
ST = {sid: st for sid, st, _ in SCENES}
def L(sid, t): return round(max(0.02, t - ST[sid]), 3)

BLUE, BLUE2, RED, INK, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
MAP = json.load(open(os.path.join(ROOT, "assets", "geo", "map.json")))
SH, POI = MAP["shapes"], MAP["poi"]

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
#root .note { position:absolute; left:0; right:0; text-align:center; font:700 28px "Inter"; color:#5b6582; letter-spacing:1px; }
#root .por { position:absolute; border-radius:50%; overflow:hidden; background:#1d2948; }
#root .por img { width:100%; height:100%; object-fit:cover; filter:grayscale(1) contrast(1.08) brightness(1.05); }
#root .mlab { position:absolute; font-family:"Inter"; font-weight:900; line-height:1; letter-spacing:5px; white-space:nowrap; }
#root .q { position:absolute; font:900 150px "Inter"; line-height:1; color:#2f6bff; }
"""

def portrait(pid, x, y, size, ring=RED, glow=True):
    sh = f"box-shadow:0 0 0 {max(5, size // 40)}px {ring}" + (f",0 0 {size // 3}px {ring}88" if glow else "")
    return (f'<div class="por" id="{pid}" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;{sh}">'
            f'<img src="../assets/photos/padilla-sq.jpg"></div>')
def count_js(sel, a, b, t, d, fmt, ease="power2.out"):
    return (f'{{const el=document.querySelector("{sel}");const o={{v:{a}}};'
            f'tl.fromTo(o,{{v:{a}}},{{v:{b},duration:{d},ease:"{ease}",onUpdate:()=>{{const v=o.v;el.textContent={fmt};}}}},{t});}}\n')
def pop(sel, t, s=1.35, d=.32):
    return f'tl.fromTo("{sel}",{{opacity:0,scale:{s}}},{{opacity:1,scale:1,duration:{d},ease:"back.out(2.2)"}},{t});\n'
def rise(sel, t, y=60, d=.45):
    return f'tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"power3.out"}},{t});\n'
def slide(sel, t, x=-120, d=.4):
    return f'tl.fromTo("{sel}",{{opacity:0,x:{x}}},{{opacity:1,x:0,duration:{d},ease:"power3.out"}},{t});\n'
def hide(sel): return f'tl.set("{sel}",{{opacity:0}},0);'
def lab(i, t, x, y, col=DIM, size=28, right=False):
    return f'<div class="mlab" id="{i}" style="{"right" if right else "left"}:{x:.0f}px;top:{y:.0f}px;color:{col};font-size:{size}px">{t}</div>'
def person(pid, x, y, s=.8):
    return (f'<svg id="{pid}" style="position:absolute;left:{x}px;top:{y}px;overflow:visible" width="{160*s:.0f}" height="{200*s:.0f}" viewBox="0 0 160 200">'
            f'<g fill="{DIM2}"><circle cx="80" cy="58" r="40"/><path d="M8 200c4-62 32-88 72-88s68 26 72 88"/></g></svg>')

S = {}
F = 0.033

# ------------------------------------------------------------------ 01 HOOK (frame 0 = thumbnail)
t_keji = T("paling keji")
S["hook"] = dict(css=r"""
#hook-card { left:80px; top:900px; width:920px; height:380px; }
#hook-txt { position:absolute; left:150px; top:1000px; width:800px; font:700 52px "Inter"; line-height:1.3; }
#hook-hl { color:#fff; white-space:nowrap; padding:0 10px; border-radius:10px; background:linear-gradient(#e5484d,#e5484d) no-repeat 0 0 / 0% 100%; }
#hook-src { position:absolute; left:150px; top:1222px; font:700 28px "Inter"; letter-spacing:3px; color:#8a93ad; }
#hook-name { top:790px; }
""", html=f"""
<div class="kick">FILIPINA · DALAM BAHASA MELAYU</div>
{portrait("hook-por", 360, 400, 360)}
<div class="c" id="hook-name"><span class="pill pw">SENATOR ROBIN PADILLA</span></div>
<div class="glass" id="hook-card"></div><div class="q" style="left:120px;top:890px">“</div>
<div id="hook-txt">…perbuatan <span id="hook-hl">paling keji</span> dan menghina pada tahun ini</div>
<div id="hook-src">FACEBOOK · 18 DIS 2026</div>
""", js='tl.to("#hook-por",{scale:1.04,duration:3.5,ease:"none"},0);\n'
    + 'tl.fromTo("#hook-name",{scale:1},{scale:1.08,duration:.14,yoyo:true,repeat:1},0.3);\n'
    + f'tl.fromTo("#hook-hl",{{backgroundSize:"0% 100%"}},{{backgroundSize:"100% 100%",duration:.35,ease:"power2.out"}},{L("hook", t_keji)});\n'
    + f'tl.fromTo("#hook-card",{{scale:1}},{{scale:1.04,duration:.12,yoyo:true,repeat:1}},{L("hook", T("keji")) + .1});\n')

# ------------------------------------------------------------------ 02 KES: map, boat Sitangkai -> Tanjung Batu
VB = (250, 230, 600, 400); MS = 1080 / VB[2]; MY0 = 540
mp = lambda k: ((POI[k][0] - VB[0]) * MS, MY0 + (POI[k][1] - VB[1]) * MS)
sx, sy = POI["sitangkai"]; bx, by = POI["tgbatu"]
t_8 = T("8"); t_7 = T("tujuh"); t_lhd = T("perairan")
def mapsvg(pid, vb, w, extra="", sabah_id=None):
    sc = vb[2] / w
    return (f'<svg id="{pid}" style="position:absolute;left:0;top:0;overflow:visible" width="{w}" height="{w*vb[3]/vb[2]:.0f}" viewBox="{" ".join(map(str, vb))}">'
            f'<path d="{SH["indo"]}" fill="#0c1226" stroke="rgba(255,255,255,.12)" stroke-width="{1.5*sc:.2f}"/>'
            f'<path d="{SH["ph"]}" fill="#0c1226" stroke="rgba(255,255,255,.24)" stroke-width="{1.5*sc:.2f}"/>'
            f'<path {f"id={chr(34)}{sabah_id}{chr(34)}" if sabah_id else ""} d="{SH["sabah"]}" fill="#16224a" stroke="{BLUE2}" stroke-width="{3*sc:.2f}" style="filter:drop-shadow(0 0 {8*sc:.1f}px {BLUE})"/>'
            + extra + '</svg>')
sc2 = VB[2] / 1080
boat = (f'<path id="kes-route" d="M{sx} {sy} Q {sx-10} {by+40} {bx+8} {by+6}" fill="none" stroke="#fff" stroke-width="{3.5*sc2:.2f}" stroke-linecap="butt" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>'
        f'<circle cx="{sx}" cy="{sy}" r="{8*sc2:.1f}" fill="#fff"/>'
        f'<circle cx="{POI["lahaddatu"][0]}" cy="{POI["lahaddatu"][1]}" r="{8*sc2:.1f}" fill="#fff"/>'
        f'<circle id="kes-ring" cx="{bx}" cy="{by}" r="{26*sc2:.1f}" fill="none" stroke="{RED}" stroke-width="{4*sc2:.1f}"/>'
        f'<circle id="kes-pin" cx="{bx}" cy="{by}" r="{11*sc2:.1f}" fill="{RED}" style="filter:drop-shadow(0 0 {12*sc2:.1f}px {RED})"/>')
lx, ly = mp("lahaddatu"); tx_, ty_ = mp("tgbatu"); sx_, sy_ = mp("sitangkai")
S["kes"] = dict(css=r"""
#kes-map { position:absolute; left:0; top:540px; width:1080px; height:720px; }
#kes-7 { position:absolute; left:640px; top:410px; font:900 210px "Inter"; line-height:.9; color:#e5484d; text-shadow:0 0 80px rgba(229,72,77,.5); }
#kes-7l { position:absolute; left:780px; top:440px; font:900 36px "Inter"; line-height:1.15; }
#kes-d { position:absolute; left:70px; top:430px; }
""", html='<div class="kick">PERAIRAN SABAH</div>'
    f'<div id="kes-map">{mapsvg("kes-svg", VB, 1080, boat)}</div>'
    + lab("kes-l1", "SABAH", 120, 660, BLUE2, 36) + lab("kes-l2", "LAHAD DATU", 1080 - lx + 24, ly + 24, INK, 28, right=True)
    + lab("kes-l3", "TANJUNG BATU", tx_ - 90, ty_ - 80, RED, 30) + lab("kes-l4", "SITANGKAI", sx_ + 24, sy_ + 20, DIM, 28)
    + lab("kes-l5", "TAWI-TAWI · FILIPINA", 560, 1160, DIM, 28)
    + '<div id="kes-7">7</div><div id="kes-7l">LELAKI<br><span style="color:#8a93ad">DITAHAN</span></div>'
    + '<div id="kes-d"><span class="pill pw">8 DIS 2026</span></div>',
js=rise("#kes-map", 0, 50, .45) + hide("#kes-d") + pop("#kes-d", L("kes", t_8), 1.5, .3)
   + hide("#kes-7") + hide("#kes-7l") + pop("#kes-7", L("kes", t_7), 1.7, .32) + rise("#kes-7l", L("kes", t_7) + .1, 20, .3)
   + hide("#kes-l4") + hide("#kes-l5") + f'tl.to(["#kes-l4","#kes-l5"],{{opacity:1,duration:.3}},{L("kes", T("tawi-tawi"))});\n'
   + f'tl.to("#kes-route",{{strokeDashoffset:0,duration:1.0,ease:"power1.inOut"}},{L("kes", T("tawi-tawi")) + .2});\n'
   + hide("#kes-pin") + hide("#kes-ring") + hide("#kes-l3")
   + f'tl.fromTo("#kes-pin",{{opacity:0,scale:2.5,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{L("kes", T("ditahan"))});\n'
   + f'tl.to("#kes-l3",{{opacity:1,duration:.25}},{L("kes", T("ditahan"))});\n'
   + f'tl.fromTo("#kes-ring",{{opacity:1,scale:.4,transformOrigin:"50% 50%"}},{{opacity:0,scale:2.4,duration:1,ease:"power2.out",repeat:2}},{L("kes", T("ditahan")) + .2});\n'
   + f'tl.fromTo("#kes-l2",{{color:"{INK}"}},{{color:"#ffffff",duration:.2}},{L("kes", T("lahad"))});\n')

# ------------------------------------------------------------------ 03 SENJATA rows
ROWS = [("PISTOL", "TAURUS · COLT · GLOCK", "pr", T("pistol")), ("RAIFAL", "GALIL ACE · BUSHMASTER", "pr", T("raifal")),
        ("RAIFAL", "COLT AR-15", "pr", T("ar-15")), ("+", "PELURU & PERALATAN", "pw", T("ar-15") + .55)]
S["senjata"] = dict(css=r"""
#root .row { position:absolute; left:70px; width:940px; height:140px; }
#root .rp { position:absolute; left:40px; top:40px; }
#root .rt { position:absolute; top:48px; font:900 42px "Inter"; line-height:1; letter-spacing:1px; color:#fff; white-space:nowrap; }
""", html='<div class="kick">APA ADA DALAM BOT</div>'
    + "".join(f'<div class="row glass" id="sj-r{i}" style="top:{430+i*170}px"><div class="rp"><span class="pill {c}">{a}</span></div>'
              f'<div class="rt" style="left:{260 if a != "+" else 170}px">{b}</div></div>' for i, (a, b, c, _) in enumerate(ROWS))
    + '<div class="note" id="sj-n" style="top:1140px">*bilangan senjata tidak didedahkan · sumber: The Star</div>',
js="".join(hide(f"#sj-r{i}") + slide(f"#sj-r{i}", L("senjata", t) - .05) for i, (_, _, _, t) in enumerate(ROWS))
   + f'tl.fromTo("#sj-r2",{{scale:1}},{{scale:1.05,duration:.14,yoyo:true,repeat:1}},{L("senjata", T("ar-15")) + .3});\n'
   + hide("#sj-n") + f'tl.to("#sj-n",{{opacity:1,duration:.4}},{L("senjata", T("ar-15")) + .8});\n')

# ------------------------------------------------------------------ 04 HUKUM bars 10/4/1 -> 15
t_ms = T("mengaku"); t_15 = T("15"); t_5o = T("5 orang")
BARS = [(10, "SENJATA<br>API", RED), (4, "AKTA<br>SENJATA", BLUE), (1, "MASUK<br>HARAM", BLUE)]
S["hukum"] = dict(css=r"""
#root .bar { position:absolute; width:150px; border-radius:14px 14px 4px 4px; transform-origin:50% 100%; }
#root .bv { position:absolute; width:150px; text-align:center; font:900 56px "Inter"; line-height:1; }
#root .bl { position:absolute; width:200px; text-align:center; font:900 28px "Inter"; line-height:1.2; letter-spacing:1px; color:#8a93ad; }
#hk-15 { position:absolute; left:700px; top:600px; width:360px; text-align:center; }
#hk-n { font:900 230px "Inter"; line-height:.9; letter-spacing:-6px; color:#e5484d; text-shadow:0 0 80px rgba(229,72,77,.5); }
#hk-p { top:420px; } #hk-s { top:1200px; }
""", html='<div class="kick">MAHKAMAH SESYEN LAHAD DATU · 17 DIS</div>'
    '<div class="c" id="hk-p"><span class="pill pw">7 / 7 MENGAKU SALAH</span></div>'
    + "".join(f'<div class="bar" id="hk-b{i}" style="left:{90+i*200}px;top:{1090-v*52}px;height:{v*52}px;background:{c};box-shadow:0 0 30px {c}66"></div>'
              f'<div class="bv" id="hk-v{i}" style="left:{90+i*200}px;top:{1090-v*52-70}px">{v}</div>'
              f'<div class="bl" id="hk-l{i}" style="left:{65+i*200}px;top:1110px">{t}</div>' for i, (v, t, c) in enumerate(BARS))
    + '<div id="hk-15"><div id="hk-n">0</div><div style="font:900 42px Inter;letter-spacing:6px;margin-top:14px">TAHUN</div>'
      '<div style="font:700 30px Inter;color:#8a93ad;margin-top:10px">SEORANG</div></div>'
    + '<div class="c" id="hk-s"><span class="pill pr">24 SEBATAN × 5 ORANG</span></div>'
    + '<div class="note" id="hk-x" style="top:1310px">2 dikecualikan sebab umur</div>',
js=hide("#hk-p") + pop("#hk-p", L("hukum", t_ms), 1.5, .3)
   + "".join(f'tl.fromTo("#hk-b{i}",{{scaleY:0}},{{scaleY:1,duration:.4,ease:"back.out(1.3)"}},{L("hukum", t_ms) + .35 + i*.3:.2f});\n'
             + hide(f"#hk-v{i}") + pop(f"#hk-v{i}", L("hukum", t_ms) + .55 + i*.3, 1.4, .25) for i in range(3))
   + hide("#hk-15") + f'tl.to("#hk-15",{{opacity:1,duration:.15}},{L("hukum", t_15) - .05});\n'
   + count_js("#hk-n", 0, 15, L("hukum", t_15), .6, "Math.round(v)")
   + f'tl.fromTo("#hk-15",{{scale:1}},{{scale:1.1,duration:.14,yoyo:true,repeat:1}},{L("hukum", t_15) + .6});\n'
   + hide("#hk-s") + pop("#hk-s", L("hukum", t_15) + .9, 1.6, .3) + hide("#hk-x") + f'tl.to("#hk-x",{{opacity:1,duration:.3}},{L("hukum", t_15) + 1.1});\n')

# ------------------------------------------------------------------ 05 POLIS
t_han = T("hanyut"); t_sah = T("sahkan"); t_2 = T("2", after=t_sah)
S["polis"] = dict(css=r"""
#pl-card { left:80px; top:420px; width:920px; height:330px; }
#pl-t { position:absolute; left:150px; top:500px; width:780px; font:900 66px "Inter"; line-height:1.15; }
#pl-src { position:absolute; left:150px; top:680px; font:700 28px "Inter"; letter-spacing:3px; color:#8a93ad; }
#pl-p { position:absolute; left:90px; top:1080px; }
""", html='<div class="kick">VERSI FILIPINA</div><div class="glass" id="pl-card"></div><div class="q" style="left:120px;top:410px">“</div>'
    '<div id="pl-t">Bot <span id="pl-h" style="color:#fff">hanyut</span>,<br>dibawa arus.</div><div id="pl-src">GABENOR TAWI-TAWI · 17 DIS</div>'
    + "".join(person(f"pl-m{i}", 70 + i * 135, 880) for i in range(7))
    + '<div id="pl-p"><span class="pill pr">PNP SAHKAN: 2 ANGGOTA POLIS</span></div>'
    + '<div class="note" id="pl-n" style="top:1190px;text-align:left;left:96px">sumber: Malay Mail, 17 Dis 2026</div>',
js=rise("#pl-card", 0, 60, .4) + rise("#pl-t", .1, 40, .4)
   + f'tl.to("#pl-h",{{color:"{BLUE2}",duration:.2}},{L("polis", t_han)});\n'
   + "".join(hide(f"#pl-m{i}") + pop(f"#pl-m{i}", L("polis", T("tapi polis")) + i * .07, 1.4, .25) for i in range(7))
   + f'tl.to(["#pl-m0 g","#pl-m1 g"],{{fill:"{RED}",duration:.2}},{L("polis", t_sah)});\n'
   + f'tl.fromTo(["#pl-m0","#pl-m1"],{{y:0}},{{y:-24,duration:.15,yoyo:true,repeat:1}},{L("polis", t_sah)});\n'
   + f'tl.to(["#pl-m2","#pl-m3","#pl-m4","#pl-m5","#pl-m6"],{{opacity:.45,duration:.3}},{L("polis", t_sah) + .1});\n'
   + hide("#pl-p") + pop("#pl-p", L("polis", t_sah) + .1, 1.6, .3) + hide("#pl-n") + f'tl.to("#pl-n",{{opacity:1,duration:.3}},{L("polis", t_sah) + .4});\n')

# ------------------------------------------------------------------ 06 PADILLA map claim
VB2 = (0, 150, 1000, 560); MS2 = 1080 / VB2[2]; MY2 = 470
jx, jy = POI["jolo"]; sk = POI["sandakan"]
claim = (f'<path id="pd-claim" d="M{jx} {jy} Q 560 200 {sk[0]+20} {sk[1]}" fill="none" stroke="{RED}" stroke-width="6" stroke-linecap="butt" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" style="filter:drop-shadow(0 0 8px {RED})"/>'
         f'<circle cx="{jx}" cy="{jy}" r="9" fill="{RED}"/><circle cx="{POI["lahaddatu"][0]}" cy="{POI["lahaddatu"][1]}" r="8" fill="#fff"/>')
t_dip = T("dipertikaikan"); t_mac = T("mac"); t_tun = T("tuntut")
S["padilla"] = dict(css=r"""
#pd-map { position:absolute; left:0; top:470px; width:1080px; height:605px; }
#pd-q { position:absolute; left:330px; top:620px; } #pd-m { top:1180px; }
""", html='<div class="kick">KATA PADILLA</div>'
    f'<div id="pd-map">{mapsvg("pd-svg", VB2, 1080, claim, "pd-sabah")}</div>'
    + lab("pd-l1", "SABAH", 160, 760, BLUE2, 40) + lab("pd-l2", "SULU · FILIPINA", 60, 660, DIM, 28, right=True)
    + portrait("pd-por", 70, 400, 180)
    + '<div id="pd-q"><span class="pill pr">DIPERTIKAIKAN?</span></div>'
    + '<div class="c" id="pd-m"><span class="pill pw">MAC 2026 · GESA TUNTUT SABAH</span></div>',
js=rise("#pd-map", 0, 50, .45) + hide("#pd-por") + pop("#pd-por", .15, 1.4, .3)
   + hide("#pd-q") + pop("#pd-q", L("padilla", t_dip), 1.6, .3)
   + hide("#pd-m") + pop("#pd-m", L("padilla", t_mac), 1.5, .3)
   + f'tl.to("#pd-claim",{{strokeDashoffset:0,duration:.8,ease:"power2.inOut"}},{L("padilla", t_tun) - .3});\n'
   + f'tl.to("#pd-sabah",{{fill:"#4a1a24",duration:.15,yoyo:true,repeat:3}},{L("padilla", T("sabah", after=t_tun))});\n')

# ------------------------------------------------------------------ 07 PERANG?
t_per = T("perang"); t_tak = T("tak", after=t_per); t_takde = T("takde")
ROWS7 = [("SENATOR PADILLA", "MARAH", "pr", T("marah")), ("GABENOR TAWI-TAWI", "MERAYU", "pb", T("merayu")),
         ("AHLI PARLIMEN", "HORMAT UNDANG-UNDANG", "pb", T("hormat"))]
S["perang"] = dict(css=r"""
#pr-w { top:400px; font:900 160px "Inter"; line-height:1; letter-spacing:-4px; color:#e5484d; text-shadow:0 0 80px rgba(229,72,77,.5); }
#pr-x { position:absolute; left:90px; top:470px; width:900px; height:14px; background:#fff; border-radius:8px; transform:rotate(-6deg); transform-origin:0 50%; box-shadow:0 0 30px rgba(255,255,255,.5); }
#pr-p { top:600px; }
#root .r7 { position:absolute; left:70px; width:940px; height:124px; }
#root .r7 b { position:absolute; left:40px; top:46px; font:900 30px "Inter"; line-height:1; letter-spacing:2px; color:#8a93ad; }
#root .r7 span.pill { position:absolute; right:30px; top:32px; }
""", html='<div class="kick">FILIPINA NAK PERANG?</div><div class="c" id="pr-w">PERANG?</div><div id="pr-x"></div>'
    '<div class="c" id="pr-p"><span class="pill pb">TAK. MANILA TIADA KENYATAAN PERANG</span></div>'
    + "".join(f'<div class="r7 glass" id="pr-r{i}" style="top:{720+i*150}px"><b>{a}</b><span class="pill {c}">{v}</span></div>' for i, (a, v, c, _) in enumerate(ROWS7)),
js=hide("#pr-w") + f'tl.fromTo("#pr-w",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:.22,ease:"power4.in"}},{L("perang", t_per) - .1});\n'
   + f'tl.fromTo("#pr-w",{{x:0}},{{x:12,duration:.05,yoyo:true,repeat:5}},{L("perang", t_per) + .12});\n'
   + f'tl.fromTo("#pr-x",{{scaleX:0}},{{scaleX:1,duration:.2,ease:"power3.out"}},{L("perang", t_tak)});\n'
   + f'tl.to("#pr-w",{{opacity:.45,duration:.3}},{L("perang", t_tak) + .2});\n'
   + hide("#pr-p") + pop("#pr-p", L("perang", t_takde), 1.5, .3)
   + "".join(hide(f"#pr-r{i}") + slide(f"#pr-r{i}", L("perang", t) - .3) for i, (_, _, _, t) in enumerate(ROWS7))
   + f'tl.fromTo("#pr-r0",{{scale:1}},{{scale:1.04,duration:.14,yoyo:true,repeat:1}},{L("perang", T("senator", after=t_per))});\n')

# ------------------------------------------------------------------ 08 INGAT 2013
t_10 = T("10"); t_gug = T("gugur"); t_uu = T("undang-undang kita"); t_lem = T("lembut"); t_apa = T("apapun")
STAR = "M12 2l2.9 6.6 7.1.6-5.4 4.7 1.6 7L12 17.3 5.8 20.9l1.6-7L2 9.2l7.1-.6z"
S["ingat"] = dict(css=r"""
#ig-n { top:440px; font:900 300px "Inter"; line-height:.9; color:#fff; text-shadow:0 0 90px rgba(91,140,255,.55); }
#ig-t { top:740px; font:900 36px "Inter"; line-height:1.4; letter-spacing:6px; }
#root .st { position:absolute; top:880px; width:60px; height:60px; }
#ig-p { top:1040px; }
""", html='<div class="kick" id="ig-k">LAHAD DATU · 2013</div><div class="c" id="ig-n">0</div>'
    '<div class="c" id="ig-t">ANGGOTA KESELAMATAN<br><span style="color:#5b8cff">GUGUR</span></div>'
    + "".join(f'<svg class="st" id="ig-s{i}" style="left:{105+i*90}px" viewBox="0 0 24 24"><path d="{STAR}" fill="{BLUE}" style="filter:drop-shadow(0 0 8px {BLUE})"/></svg>' for i in range(10))
    + '<div class="c" id="ig-p"><span class="pill pw">UNDANG-UNDANG TAK BOLEH LEMBUT</span></div>'
    + '<div class="note" id="ig-x" style="top:1150px">apa pun niat mereka · polis tidak ulas motif</div>',
js=hide("#ig-n") + hide("#ig-t") + f'tl.to("#ig-n",{{opacity:1,duration:.5}},{L("ingat", t_10) - .1});\n'
   + count_js("#ig-n", 0, 10, L("ingat", t_10), .7, "Math.round(v)")
   + f'tl.fromTo("#ig-t",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.6}},{L("ingat", t_10) + .4});\n'
   + "".join(f'tl.fromTo("#ig-s{i}",{{opacity:0,scale:.3}},{{opacity:1,scale:1,duration:.35,ease:"back.out(2)"}},{L("ingat", t_gug) - .4 + i * .16:.2f});\n' for i in range(10))
   + hide("#ig-x") + f'tl.to("#ig-x",{{opacity:1,duration:.4}},{L("ingat", t_apa)});\n'
   + hide("#ig-p") + pop("#ig-p", L("ingat", t_uu), 1.5, .3)
   + f'tl.fromTo("#ig-p",{{scale:1}},{{scale:1.1,duration:.14,yoyo:true,repeat:1}},{L("ingat", t_lem)});\n')

# ------------------------------------------------------------------ 09 SABAH KITA ending
t_sb = T("sabah bukan"); t_dir = T("dirunding"); t_set = T("setuju")
S["sabah"] = dict(css=r"""
#sb-a, #sb-b { top:450px; font:900 190px "Inter"; line-height:1; letter-spacing:-4px; }
#sb-a { color:#5b8cff; text-shadow:0 0 80px rgba(47,107,255,.6); } #sb-b { top:640px; color:#fff; }
#sb-p { top:850px; }
#sb-box { left:90px; top:980px; width:900px; height:130px; border-radius:70px; }
#sb-tx { position:absolute; left:150px; top:1025px; font:700 44px "Inter"; line-height:1; white-space:pre; }
#sb-cur { color:#5b8cff; }
#sb-send { position:absolute; left:870px; top:995px; width:100px; height:100px; border-radius:50%; background:#2f6bff; font:900 46px "Inter"; line-height:100px; text-align:center; box-shadow:0 0 30px #2f6bff; }
#sb-k { top:1180px; }
""", html='<div class="kick">BUKAN UNTUK DIRUNDING</div><div class="c" id="sb-a">SABAH</div><div class="c" id="sb-b">KITA</div>'
    '<div class="c" id="sb-p"><span class="pill pw">DALAM MALAYSIA SEJAK 1963</span></div>'
    '<div class="glass" id="sb-box"></div><div id="sb-tx"><span id="sb-t"></span><span id="sb-cur">|</span></div><div id="sb-send">↑</div>'
    '<div class="c" id="sb-k"><span class="pill pb">TULIS “SABAH KITA” KAT KOMEN ↓</span></div>',
js=pop("#sb-a", .05, 1.6, .3) + hide("#sb-b") + pop("#sb-b", L("sabah", T("bukan", after=t_sb - .1)), 1.6, .3)
   + hide("#sb-p") + pop("#sb-p", L("sabah", t_dir), 1.5, .3)
   + hide("#sb-box") + hide("#sb-tx") + hide("#sb-send") + rise("#sb-box", L("sabah", t_set), 40, .35)
   + f'tl.to(["#sb-tx","#sb-send"],{{opacity:1,duration:.2}},{L("sabah", t_set) + .2});\n'
   + count_js("#sb-t", 0, 10, L("sabah", t_set) + .45, 1.0, '"Sabah kita".slice(0,Math.round(v))', "none")
   + f'tl.fromTo("#sb-cur",{{opacity:1}},{{opacity:0,duration:.25,repeat:9,yoyo:true}},{L("sabah", t_set) + .2});\n'
   + f'tl.fromTo("#sb-send",{{scale:1}},{{scale:1.2,duration:.12,yoyo:true,repeat:1}},{L("sabah", t_set) + 1.55});\n'
   + hide("#sb-k") + pop("#sb-k", L("sabah", t_set) + 1.7, 1.5, .35)
   + f'tl.fromTo("#sb-k",{{scale:1}},{{scale:1.06,duration:.45,yoyo:true,repeat:1,ease:"sine.inOut"}},{L("sabah", t_set) + 2.2});\n')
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
KEY_RED = {"keji”.", "“paling", "marah,", "15", "AR-15.", "disebat.", "sahkan,", "dipertikaikan.", "perang", "marah", "senator.", "raifal", "Tawi-Tawi"}
KEY_BLUE = {"Tak.", "Takde", "merayu", "hormat", "undang-undang", "10", "gugur", "lembut.", "Sabah", "dirunding.", "Malaysia."}
def color(w):
    t = w["text"]
    if t == "Tawi-Tawi" and w["start"] > 9.5: return None
    if t == "perang" and w["start"] > 37: return None
    if t == "Malaysia." and w["start"] < 40: return None
    return RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("Bahasa", "Melayu"), ("Lahad", "Datu."), ("anggota", "keselamatan"), ("tak", "boleh"), ("15", "tahun")}
def split_bal(ws):
    if ln(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(ln(ws[:k]), ln(ws[k:])) + (40 if (ws[k-1]["text"], ws[k]["text"]) in NOBREAK else 0) + (12 if ws[k]["text"].lower().strip(",.") in ("ini", "pun", "lagi") else 0) + (8 if ws[k-1]["text"].lower() in ("di", "ke", "dan", "yang", "kat", "untuk", "daripada", "kepada", "pada", "ini") else 0))
    return split_bal(ws[:best]) + split_bal(ws[best:])
sents, cur = [], []
for j, w in enumerate(W_):
    cur.append(w); nxt = W_[j+1] if j + 1 < len(W_) else None
    if nxt is None or re.search(r"[.?!…]$", w["text"]) or nxt["start"] - w["end"] > 0.35:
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
OVERRIDE = {
    "Seorang senator Filipina tulis dalam Bahasa Melayu… dan panggil Malaysia “paling keji”.": ["Seorang senator Filipina", "tulis dalam Bahasa Melayu…", "dan panggil Malaysia", "“paling keji”."],
    "Jadi, Filipina nak isytihar perang ke?": ["Jadi, Filipina nak", "isytihar perang ke?"],
    "Jadi, bila bot bawa raifal masuk lagi,": ["Jadi, bila bot bawa", "raifal masuk lagi,"],
    "Senator sama yang Mac lalu gesa Filipina tuntut semula Sabah.": ["Senator sama yang Mac lalu", "gesa Filipina tuntut semula Sabah."],
    "Tawi-Tawi sendiri merayu dan kata mereka hormat undang-undang Malaysia.": ["Tawi-Tawi sendiri merayu,", "dan kata mereka hormat", "undang-undang Malaysia."],
    "Dalam bot mereka, pistol Glock, Colt dan raifal AR-15.": ["Dalam bot mereka:", "pistol Glock, Colt,", "dan raifal AR-15."],
}
for key, lines in OVERRIDE.items():
    for a in range(len(groups)):
        for b_ in range(a + 1, len(groups) + 1):
            if " ".join(gtxt(g) for g in groups[a:b_]) == key:
                flat = [w for g in groups[a:b_] for w in g]; new = []
                for line in lines:
                    n = len(line.split()); new.append(flat[:n]); flat = flat[n:]
                groups[a:b_] = new; break
        else: continue
        break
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
RED_ON = [(0, .45), (C_KES, .3), (C_SEN, .55), (C_POL, .2), (C_PAD, .5), (C_PER, .55), (t_takde, .15), (C_13 - .2, 0), (C_END, 0)]
BLUE_ON = [(C_13 - .2, .35), (t_10, .7), (C_END, 1)]
red_js = "".join(f'tl.to("#b-red",{{opacity:{a},duration:.4}},{max(0, t):.2f});\n' for t, a in RED_ON)
red_js += "".join(f'tl.to("#b-blue",{{opacity:{a},duration:.6}},{t:.2f});\n' for t, a in BLUE_ON)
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
#clk-a {{ background:rgba(229,72,77,.18); border:2px solid rgba(229,72,77,.75); }} #clk-a i {{ background:#e5484d; }}
#captions {{ z-index:15; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bg" data-layout-ignore></div>
  <div id="grid" data-layout-ignore></div>
  <div class="blob" id="b-blue" data-layout-ignore></div>
  <div class="blob" id="b-red" data-layout-ignore></div>
  <div id="topbar"><i></i>SABAH 2026 · ISU SEMASA</div>
  <div class="clk" id="clk-a"><i></i>15 TAHUN</div>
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
{red_js}tl.set("#clk-a",{{scale:1}},0);
tl.to("#clk-a",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},0.3);
tl.to("#clk-a",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},{t_15:.2f});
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
json.dump({"scenes": SCENES, "beats": {k: v for k, v in globals().items() if k.startswith("t") and isinstance(v, (int, float)) and not isinstance(v, bool)}, "total": TOTAL, "r3": [r[3] for r in ROWS], "r7": [r[3] for r in ROWS7], "pstart": T("tapi polis")},
          open(os.path.join(ROOT, "assets", "beats.json"), "w"), indent=1)
print("TOTAL", TOTAL); print(SCENES); print("groups:", len(groups)); print(" | ".join(gtxt(g) for g in groups))
