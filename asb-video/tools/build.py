#!/usr/bin/env python3
"""Build index.html + compositions/*.html for asb-video ("ASB Tembus 6 Sen"), MERAH BIRU look
+ ASNB infographic clippings + a 2D character scene. Builder pattern from siasatan-video/tools/build.py.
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
MERGE = {("di", "beku"): "dibeku", ("mai", "asnb"): "myASNB"}
FIX = {"Desember,": "Disember,", "Bukit": "Buka", "keluarga": "family", "200": "dua peratus", "ASB?": "ASB?"}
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

C_LAPAN = T("simpan penuh") - 0.1
C_KERAT = T("enam sen seunit") - 0.1
C_JUM = T("jumlah") - 0.1
C_KIRA = T("simpan 10") - 0.1
C_WATAK = T("tapi ingat") - 0.1
C_BAND = T("banding") - 0.1
C_BEKU = T("satu lagi") - 0.1
C_SHARE = T("ada family") - 0.1
CUTS = [0.0, C_LAPAN, C_KERAT, C_JUM, C_KIRA, C_WATAK, C_BAND, C_BEKU, C_SHARE, TOTAL]
IDS = ["hook", "lapan", "kerat", "jumlah", "kira", "watak", "banding", "beku", "share"]
SCENES = [(i, round(CUTS[k], 3), round(CUTS[k + 1] - CUTS[k], 3)) for k, i in enumerate(IDS)]
ST = {sid: st for sid, st, _ in SCENES}
def L(sid, t): return round(max(0.02, t - ST[sid]), 3)

BLUE, BLUE2, RED, INK, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
NAVY, SKIN = "#1d2948", "#e6cdb6"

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
S = {}
SKIN = "#e6cdb6"
def glass(gid, x, y, w, h, extra=""): return f'<div class="glass" id="{gid}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{extra}"></div>'
def money_js(sel, a, b, t, d, prefix="RM"):
    return count_js(sel, a, b, t, d, f'"{prefix}"+Math.round(v).toLocaleString("en-US")')

# ------------------------------------------------------------------ 01 HOOK: 7 tahun tunggu -> tembus 6 sen
t_tunggu = T("tunggu"); t_akhir = T("akhirnya"); t_tembus = T("tembus"); t_enam = T("enam")
S["hook"] = dict(css=r"""
#hk-7 { top:420px; font:900 150px "Inter"; line-height:1; letter-spacing:-5px; color:#e5484d; text-shadow:0 0 70px rgba(229,72,77,.45); }
#hk-7 small { font-size:70px; letter-spacing:6px; margin-left:16px; vertical-align:36px; }
#hk-yr { top:590px; }
#hk-6 { top:700px; font:900 270px "Inter"; line-height:1; letter-spacing:-12px; text-shadow:0 0 100px rgba(47,107,255,.65); }
#hk-sen { top:975px; font:900 92px "Inter"; line-height:1; letter-spacing:16px; }
#hk-p { top:1110px; }
""", html='<div class="kick">AMANAH SAHAM BUMIPUTERA</div>'
    '<div class="c" id="hk-7">7<small>TAHUN</small></div>'
    '<div class="c" id="hk-yr"><span class="pill" style="background:rgba(229,72,77,.16);border:2px solid rgba(229,72,77,.7);font-size:34px" id="hk-yrt">2019</span></div>'
    '<div class="c" id="hk-6">6.00</div><div class="c" id="hk-sen">SEN</div>'
    '<div class="c" id="hk-p"><span class="pill pb" style="font-size:42px;padding:24px 52px">TEMBUS 6 SEN</span></div>',
js='tl.fromTo("#hk-7",{scale:1},{scale:1.08,duration:.14,yoyo:true,repeat:1},0.1);\n'
   + count_js("#hk-yrt", 2019, 2026, 0.15, max(.6, t_akhir - .3), 'Math.round(v)+(Math.round(v)>=2026?"":"")', "power1.inOut")
   + f'tl.to("#hk-7,#hk-yr",{{opacity:.35,scale:.9,duration:.3}},{t_tembus - .15:.2f});\n'
   + hide("#hk-6") + 'tl.fromTo("#hk-6",{opacity:0,scale:1.9},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},' + f'{t_tembus:.2f});\n'
   + hide("#hk-sen") + rise("#hk-sen", t_enam + .1, 30, .3)
   + hide("#hk-p") + stamp("#hk-p", t_enam + .35, -4))

# ------------------------------------------------------------------ 02 LAPAN: RM18,000 setahun
t_simp = T("simpan penuh"); t_18 = T("18"); t_setahun = T("setahun")
S["lapan"] = dict(css=r"""
#lp-tag { top:430px; }
#lp-n { top:600px; font:900 190px "Inter"; line-height:1; letter-spacing:-7px; color:#fff; text-shadow:0 0 90px rgba(47,107,255,.6); }
#lp-p { top:850px; }
#lp-note { top:990px; font:700 30px "Inter"; line-height:1.4; color:#8a93ad; }
""", html='<div class="kick">KALAU SIMPAN PENUH</div>'
    '<div class="c" id="lp-tag"><span class="pill pw" style="font-size:36px">SIMPAN RM300,000 · HAD MAKSIMUM</span></div>'
    '<div class="c" id="lp-n">RM0</div>'
    '<div class="c" id="lp-p"><span class="pill pb" style="font-size:42px;padding:24px 52px">SETAHUN</span></div>'
    '<div class="c" id="lp-note">*andaian baki RM300,000 penuh sepanjang tahun<br>6.00 sen × 300,000 unit</div>',
js=hide("#lp-tag") + pop("#lp-tag", .1, 1.5, .3)
   + money_js("#lp-n", 0, 18000, L("lapan", t_18) - .1, max(.6, t_setahun - t_18))
   + f'tl.fromTo("#lp-n",{{scale:1}},{{scale:1.08,duration:.14,yoyo:true,repeat:1}},{L("lapan", t_setahun):.2f});\n'
   + hide("#lp-p") + pop("#lp-p", L("lapan", t_setahun), 1.6, .3)
   + hide("#lp-note") + 'tl.fromTo("#lp-note",{opacity:0},{opacity:1,duration:.4},' + f'{L("lapan", t_18) + .3:.2f});\n')

# ------------------------------------------------------------------ 03 KERATAN: official ASNB infographic + headline
t_seunit = T("seunit"); t_naik = T("naik"); t_suku = T("suku")
S["kerat"] = dict(css=r"""
#kr-card { position:absolute; left:110px; top:440px; width:860px; padding:14px; background:#fff; border-radius:12px; box-shadow:0 30px 90px rgba(0,0,0,.6), 0 0 70px rgba(47,107,255,.25); transform:rotate(-2deg); }
#kr-card img { display:block; width:832px; border-radius:6px; }
#kr-cred { position:absolute; left:110px; top:1050px; width:860px; text-align:right; font:700 28px "Inter"; color:#5b6582; letter-spacing:1px; }
#kr-head { position:absolute; left:70px; top:1100px; width:940px; padding:22px 30px; background:#eef0ff; color:#0a0f1f; border-left:12px solid #2f6bff; border-radius:8px; transform:rotate(1.2deg); box-shadow:0 20px 60px rgba(0,0,0,.5); }
#kr-head b { display:block; font:900 40px "Inter"; line-height:1.15; letter-spacing:-.5px; }
#kr-head span { display:block; margin-top:10px; font:900 24px "Inter"; letter-spacing:4px; color:#2f6bff; line-height:1; }
#kr-p { position:absolute; right:90px; top:1262px; }
""", html='<div class="kick">KENYATAAN RASMI ASNB · 17 DIS 2026</div>'
    '<div id="kr-card"><img src="../assets/news/asnb-infografik.jpg"></div>'
    '<div id="kr-cred">Infografik: ASNB (via Kosmo!)</div>'
    '<div id="kr-head"><b>ASB isytihar agihan pendapatan 6.00 sen seunit, tertinggi dalam tujuh tahun</b><span>UTUSAN MALAYSIA · 17 DIS 2026</span></div>'
    '<div id="kr-p"><span class="pill pb" style="font-size:40px;padding:22px 44px">+0.25 SEN</span></div>',
js='tl.fromTo("#kr-card",{opacity:0,y:120,rotation:-8},{opacity:1,y:0,rotation:-2,duration:.5,ease:"back.out(1.4)"},0.05);\n'
   + 'tl.fromTo("#kr-cred",{opacity:0},{opacity:1,duration:.3},.4);\n'
   + 'tl.to("#kr-card",{scale:1.05,duration:3,ease:"none"},.55);\n'
   + hide("#kr-head") + f'tl.fromTo("#kr-head",{{opacity:0,x:-160,rotation:-3}},{{opacity:1,x:0,rotation:1.2,duration:.4,ease:"power3.out"}},{L("kerat", t_seunit) - .2:.2f});\n'
   + hide("#kr-p") + pop("#kr-p", L("kerat", t_suku), 1.7, .3))

# ------------------------------------------------------------------ 04 JUMLAH: RM11.3 bilion + ASNB trend chart
t_dibayar = T("dibayar"); t_113 = T("113"); t_bil = T("bilion"); t_12 = T("12"); t_juta = T("juta")
S["jumlah"] = dict(css=r"""
#jm-n { top:400px; font:900 160px "Inter"; line-height:1; letter-spacing:-6px; text-shadow:0 0 80px rgba(47,107,255,.55); }
#jm-n small { font-size:80px; color:#5b8cff; vertical-align:56px; letter-spacing:-2px; margin-right:6px; }
#jm-b { top:580px; }
#jm-card { position:absolute; left:250px; top:690px; width:580px; padding:12px; background:#fff; border-radius:12px; box-shadow:0 30px 90px rgba(0,0,0,.6); transform:rotate(1.5deg); }
#jm-card img { display:block; width:556px; border-radius:6px; }
#jm-cred { position:absolute; left:250px; top:1245px; width:580px; text-align:right; font:700 28px "Inter"; color:#5b6582; }
#jm-p { top:1300px; }
""", html='<div class="kick">JUMLAH AGIHAN</div>'
    '<div class="c" id="jm-n"><small>RM</small><span id="jm-v">0.0</span></div>'
    '<div class="c" id="jm-b"><span class="pill pb" style="font-size:38px;padding:20px 46px">BILION</span></div>'
    '<div id="jm-card"><img src="../assets/news/asnb-trend.jpg"></div><div id="jm-cred">Infografik: ASNB (via Kosmo!)</div>'
    '<div class="c" id="jm-p"><span class="pill pw" style="font-size:32px">11.9 JUTA PEMEGANG UNIT</span></div>',
js=hide("#jm-n") + 'tl.fromTo("#jm-n",{opacity:0,scale:1.3},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},.05);\n'
   + count_js("#jm-v", 0, 11.3, L("jumlah", t_113) - .3, max(.6, t_bil - t_113 + .3), "v.toFixed(1)")
   + hide("#jm-b") + pop("#jm-b", L("jumlah", t_bil), 1.5, .3)
   + 'tl.fromTo("#jm-card",{opacity:0,y:120,rotation:8},{opacity:1,y:0,rotation:1.5,duration:.5,ease:"back.out(1.4)"},' + f'{L("jumlah", t_dibayar):.2f});\n'
   + hide("#jm-cred") + 'tl.fromTo("#jm-cred",{opacity:0},{opacity:1,duration:.3},' + f'{L("jumlah", t_dibayar) + .4:.2f});\n'
   + hide("#jm-p") + pop("#jm-p", L("jumlah", t_12), 1.5, .3))

# ------------------------------------------------------------------ 05 KIRA: 10k -> 600, 50k -> 3,000, 300k -> 18,000
t_10 = T("10"); t_600 = T("600"); t_50 = T("50"); t_3 = T("3", after=t_50)
rows, rjs = "", ""
for i, (a, b, note, tin, tval) in enumerate([("RM10,000", 600, "", t_10, t_600), ("RM50,000", 3000, "", t_50, t_3), ("RM300,000", 18000, "HAD MAKSIMUM", t_3 + .45, t_3 + .55)]):
    y = 560 + i * 190; hi = i == 2
    rows += (f'<div id="kr-r{i}" style="position:absolute;inset:0">' + glass(f"kr-g{i}", 90, y, 900, 160, "border-color:rgba(91,140,255,.7);box-shadow:0 0 60px rgba(47,107,255,.3)" if hi else "")
             + f'<div style="position:absolute;left:140px;top:{y+30}px;font:700 26px Inter;letter-spacing:4px;color:#8a93ad;line-height:1">SIMPAN{" · " + note if note else ""}</div>'
             f'<div style="position:absolute;left:140px;top:{y+72}px;font:900 54px Inter;line-height:1">{a}</div>'
             f'<div style="position:absolute;left:480px;top:{y+76}px;font:900 44px Inter;color:#5b6582;line-height:1">→</div>'
             f'<div id="kr-v{i}" style="position:absolute;right:140px;top:{y+64}px;font:900 66px Inter;line-height:1;color:{BLUE2};text-align:right">RM0</div></div>')
    rjs += (hide(f"#kr-r{i}") + f'tl.fromTo("#kr-r{i}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.4,ease:"power3.out"}},{L("kira", tin) - .1:.2f});\n'
            + money_js(f"#kr-v{i}", 0, b, L("kira", tval) - .05, .5))
S["kira"] = dict(css=r"""
#kr-q { top:420px; }
#kr-note { top:1150px; font:700 28px "Inter"; color:#5b6582; }
""".replace("kr-", "kk-"), html='<div class="kick">KIRA DIVIDEN KAU</div><div class="c" id="kk-q"><span class="pill pw" style="font-size:36px">KAU DAPAT BERAPA?</span></div>'
    + rows + '<div class="c" id="kk-note">*andaian baki penuh sepanjang tahun</div>',
js=hide("#kk-q") + pop("#kk-q", .1, 1.5, .3) + rjs)

# ------------------------------------------------------------------ 06 WATAK: baki minimum bulanan
t_ingat = T("ingat"); t_purata = T("purata"); t_bulan = T("bulan"); t_duit = T("duit"); t_lewat = T("lewat"); t_takp = T("tak dapat")
CH = r"""<svg id="wt-svg" style="position:absolute;left:0;top:0;overflow:visible" width="1080" height="1920"><g transform="translate(210,1200) scale(.9)"><g id="wt-char"><g id="wt-bob">
 <rect x="-40" y="-178" width="32" height="168" rx="14" fill="#1d2948"/><rect x="8" y="-178" width="32" height="168" rx="14" fill="#1d2948"/>
 <ellipse cx="-26" cy="-8" rx="28" ry="11" fill="#eef0ff"/><ellipse cx="26" cy="-8" rx="28" ry="11" fill="#eef0ff"/>
 <rect x="-64" y="-340" width="128" height="180" rx="38" fill="#2f6bff"/><path d="M-22 -338 L0 -300 L22 -338" fill="#eef0ff"/>
 <rect x="-14" y="-362" width="28" height="30" fill="%(s)s"/>
 <path d="M-62 -318 L-74 -262" stroke="#2f6bff" stroke-width="32" stroke-linecap="round"/><path d="M-74 -262 L-78 -200" stroke="%(s)s" stroke-width="22" stroke-linecap="round"/><circle cx="-78" cy="-194" r="16" fill="%(s)s"/>
 <g id="wt-head"><circle cx="0" cy="-410" r="54" fill="%(s)s"/><circle cx="-54" cy="-406" r="10" fill="%(s)s"/><circle cx="54" cy="-406" r="10" fill="%(s)s"/>
  <path d="M-57 -412 C-62 -482 62 -482 57 -412 C46 -446 -10 -456 -57 -412 Z" fill="#0a0f1e"/>
  <g id="wt-eyes"><ellipse cx="-19" cy="-404" rx="6.5" ry="9" fill="#0a0f1e"/><ellipse cx="19" cy="-404" rx="6.5" ry="9" fill="#0a0f1e"/></g>
  <line id="wt-brl" x1="-30" y1="-424" x2="-10" y2="-427" stroke="#0a0f1e" stroke-width="5" stroke-linecap="round"/>
  <line id="wt-brr" x1="10" y1="-427" x2="30" y2="-424" stroke="#0a0f1e" stroke-width="5" stroke-linecap="round"/>
  <path id="wt-smile" d="M-16 -380 Q0 -366 16 -380" fill="none" stroke="#0a0f1e" stroke-width="5" stroke-linecap="round"/>
  <path id="wt-sad" d="M-16 -372 Q0 -386 16 -372" fill="none" stroke="#0a0f1e" stroke-width="5" stroke-linecap="round" opacity="0"/>
  <path id="wt-sweat" d="M44 -452 C36 -436 40 -428 46 -428 C52 -428 56 -436 44 -452 Z" fill="#8fb3ff" opacity="0"/></g>
 <g id="wt-ra"><path d="M62 -318 L104 -360" stroke="#2f6bff" stroke-width="32" stroke-linecap="round"/><path d="M104 -360 L150 -386" stroke="%(s)s" stroke-width="22" stroke-linecap="round"/><circle cx="154" cy="-390" r="16" fill="%(s)s"/></g>
</g></g></g></svg>""" % dict(s=SKIN)
mb = ""
for i, m in enumerate(["J", "F", "M", "A", "M", "J", "J", "O", "S", "O", "N", "D"]):
    x = 400 + i * 52; last = i == 11
    mb += (f'<div id="wt-b{i}" style="position:absolute;left:{x}px;top:{1150 - (40 if last else 60)}px;width:38px;height:{40 if last else 60}px;border-radius:8px 8px 0 0;background:{RED};opacity:.85;transform-origin:50% 100%"></div>'
           f'<div class="wt-ml" style="position:absolute;left:{x-9}px;width:56px;text-align:center;top:1170px;font:900 28px Inter;line-height:1;color:{DIM2}">{m}</div>')
S["watak"] = dict(css=r"""
#wt-p { top:420px; }
#wt-note { position:absolute; left:290px; top:690px; width:120px; height:66px; border-radius:10px; background:#dfe7ff; border:4px solid #2f6bff; font:900 30px "Inter"; line-height:58px; color:#0a0f1f; text-align:center; box-shadow:0 0 30px rgba(47,107,255,.6); }
#wt-q { position:absolute; left:250px; top:560px; padding:16px 26px; border-radius:28px; background:#fff; color:#0a0f1f; font:900 44px "Inter"; line-height:1; }
#wt-end { top:1250px; }
#wt-dl { position:absolute; left:952px; top:1210px; font:900 28px "Inter"; color:#fff; line-height:1; }
""", html='<div class="kick">TAPI INGAT…</div>'
    '<div class="c" id="wt-p"><span class="pill pr" style="font-size:30px">DIKIRA IKUT BAKI MINIMUM BULANAN</span></div>'
    + CH + mb + '<div id="wt-note">RM</div><div id="wt-q">?!</div>'
    '<div class="c" id="wt-end"><span class="pill pw" style="font-size:30px">MASUK LEWAT = TAK DAPAT PENUH</span></div>',
js=('tl.fromTo("#wt-char",{y:30,opacity:0},{y:0,opacity:1,duration:.4,ease:"back.out(1.6)"},0.05);\n'
    'tl.fromTo("#wt-bob",{y:0},{y:-5,duration:.5,yoyo:true,repeat:9,ease:"sine.inOut"},0.4);\n'
    'tl.fromTo("#wt-eyes",{scaleY:1},{scaleY:.1,duration:.07,yoyo:true,repeat:1,transformOrigin:"50% 50%"},1.2);\n'
    + hide("#wt-p") + pop("#wt-p", L("watak", t_purata) - .1, 1.5, .3)
    + "".join(f'tl.fromTo("#wt-b{i}",{{scaleY:0}},{{scaleY:1,duration:.22,ease:"back.out(2)"}},{L("watak", t_bulan) - .6 + i * .06:.2f});\n' for i in range(12))
    + hide(".wt-ml") + f'tl.fromTo(".wt-ml",{{opacity:0}},{{opacity:1,duration:.3}},{L("watak", t_bulan) - .6:.2f});\n'
    + hide("#wt-note") + 'tl.fromTo("#wt-note",{opacity:0,scale:.4},{opacity:1,scale:1,duration:.25,ease:"back.out(2)"},.5);\n'
    + f'tl.to("#wt-note",{{keyframes:[{{x:330,y:-120,rotation:200,duration:.35,ease:"power1.out"}},{{x:670,y:370,rotation:400,scale:.6,duration:.35,ease:"power1.in"}}]}},{L("watak", t_duit):.2f});\n'
    + f'tl.to("#wt-note",{{opacity:0,duration:.1}},{L("watak", t_duit) + .7:.2f});\n'
    + f'tl.to("#wt-b11",{{scaleY:8.25,background:"{BLUE}",opacity:1,boxShadow:"0 0 40px rgba(47,107,255,.7)",duration:.35,ease:"back.out(1.6)"}},{L("watak", t_duit) + .7:.2f});\n'
    + f'tl.to("#wt-smile",{{opacity:0,duration:.1}},{L("watak", t_lewat):.2f});\n'
    + f'tl.to("#wt-sad",{{opacity:1,duration:.1}},{L("watak", t_lewat):.2f});\n'
    + f'tl.to("#wt-brl",{{rotation:-14,y:-4,transformOrigin:"100% 50%",duration:.15}},{L("watak", t_lewat):.2f});\n'
    + f'tl.to("#wt-brr",{{rotation:14,y:-4,transformOrigin:"0% 50%",duration:.15}},{L("watak", t_lewat):.2f});\n'
    + f'tl.to("#wt-sweat",{{opacity:1,duration:.15}},{L("watak", t_lewat) + .2:.2f});\n'
    + f'tl.fromTo("#wt-sweat",{{y:0}},{{y:22,duration:.8,ease:"power1.in"}},{L("watak", t_lewat) + .2:.2f});\n'
    + hide("#wt-q") + pop("#wt-q", L("watak", t_lewat) + .1, 1.7, .3)
    + hide("#wt-end") + stamp("#wt-end", L("watak", t_takp), -3)))

# ------------------------------------------------------------------ 07 BANDING: ASB 6% vs FD ~1.95%
t_sekitar = T("sekitar"); t_je = T("je", after=t_sekitar)
S["banding"] = dict(css=r"""
#bd-a { position:absolute; left:200px; top:560px; width:240px; height:600px; border-radius:24px 24px 0 0; background:#2f6bff; box-shadow:0 0 80px rgba(47,107,255,.55); transform-origin:50% 100%; }
#bd-b { position:absolute; left:640px; top:965px; width:240px; height:195px; border-radius:24px 24px 0 0; background:#2a3352; transform-origin:50% 100%; }
#bd-al, #bd-bl, #bd-an, #bd-bn { position:absolute; width:280px; text-align:center; line-height:1; }
#bd-an { left:180px; top:470px; font:900 72px "Inter"; }
#bd-bn { left:620px; top:880px; font:900 64px "Inter"; color:#8a93ad; }
#bd-al { left:180px; top:1185px; font:900 32px "Inter"; letter-spacing:4px; }
#bd-bl { left:620px; top:1185px; font:900 30px "Inter"; letter-spacing:3px; color:#8a93ad; }
#bd-p { position:absolute; left:640px; top:640px; }
""", html='<div class="kick">BANDING SIMPANAN TETAP</div><div id="bd-a"></div><div id="bd-b"></div>'
    '<div id="bd-an">6.00%</div><div id="bd-bn">±1.95%</div><div id="bd-al">ASB</div><div id="bd-bl">FD 12 BULAN</div>'
    '<div id="bd-p"><span class="pill pb" style="font-size:38px">±3X GANDA</span></div>',
js='tl.fromTo("#bd-a",{scaleY:0},{scaleY:1,duration:.5,ease:"back.out(1.3)"},.1);\n'
   + hide("#bd-an") + rise("#bd-an", .45, 20, .3) + 'tl.fromTo("#bd-al",{opacity:0},{opacity:1,duration:.3},.2);\n'
   + hide("#bd-b") + f'tl.fromTo("#bd-b",{{opacity:1,scaleY:0}},{{opacity:1,scaleY:1,duration:.45,ease:"back.out(1.3)"}},{L("banding", t_sekitar) - .2:.2f});\n'
   + hide("#bd-bn") + rise("#bd-bn", L("banding", t_sekitar) + .2, 20, .3) + hide("#bd-bl") + 'tl.fromTo("#bd-bl",{opacity:0},{opacity:1,duration:.3},' + f'{L("banding", t_sekitar):.2f});\n'
   + hide("#bd-p") + pop("#bd-p", L("banding", t_je) - .3, 1.7, .3))

# ------------------------------------------------------------------ 08 BEKU: 26-31 Dis
t_26 = T("26"); t_31 = T("31"); t_beku = T("dibeku"); t_buka = T("buka"); t_jan = T("januari"); t_my = T("myasnb")
cells, cjs = "", ""
for d in range(1, 32):
    i = d  # Dec 2026 starts Tuesday; Monday-first grid -> offset 1
    col, row = i % 7, i // 7
    x = 120 + col * 122; y = 560 + row * 100
    cells += (f'<div id="bk-d{d}" style="position:absolute;left:{x}px;top:{y}px;width:108px;height:86px;border-radius:16px;background:rgba(14,18,32,.82);'
              f'border:2px solid rgba(255,255,255,.08);font:900 34px Inter;line-height:84px;text-align:center;color:#8a93ad">{d}</div>')
    if d >= 26:
        tt = L("beku", t_26) + (d - 26) * max(.12, (t_31 - t_26) / 5)
        cjs += f'tl.to("#bk-d{d}",{{background:"rgba(229,72,77,.85)",borderColor:"#e5484d",color:"#fff",boxShadow:"0 0 40px rgba(229,72,77,.45)",duration:.15}},{tt:.2f});\n'
S["beku"] = dict(css=r"""
#bk-st { position:absolute; left:640px; top:968px; padding:14px 24px; border:8px solid #e5484d; border-radius:20px; color:#e5484d; background:rgba(14,18,32,.75); font:900 50px "Inter"; line-height:1; box-shadow:0 0 50px rgba(229,72,77,.45); }
#bk-p1, #bk-p2 { top:1180px; }
#bk-p2 { top:1290px; }
""", html='<div class="kick">DISEMBER 2026</div>'
    + "".join(f'<div style="position:absolute;left:{120 + k*122}px;width:108px;text-align:center;top:510px;font:900 28px Inter;color:#5b6582;line-height:1">{n}</div>' for k, n in enumerate("ISRKJSA"))
    + cells + '<div id="bk-st">DIBEKU</div>'
    '<div class="c" id="bk-p1"><span class="pill pb" style="font-size:32px">BUKA SEMULA 1 JAN · myASNB</span></div>'
    '<div class="c" id="bk-p2"><span class="pill pw" style="font-size:28px">4 JAN · CAWANGAN / EJEN</span></div>',
js=cjs
   + hide("#bk-st") + stamp("#bk-st", L("beku", t_beku), -7)
   + hide("#bk-p1") + pop("#bk-p1", L("beku", t_buka), 1.5, .3)
   + hide("#bk-p2") + pop("#bk-p2", L("beku", t_my), 1.4, .3))

# ------------------------------------------------------------------ 09 SHARE (ending)
t_ada = T("ada family"); t_share = T("share")
S["share"] = dict(css=r"""
#sh-card { left:90px; top:440px; width:900px; height:620px; }
#sh-av { position:absolute; left:130px; top:480px; width:70px; height:70px; border-radius:50%; background:#2f6bff; font:900 34px "Inter"; line-height:70px; text-align:center; }
#sh-t { position:absolute; left:220px; top:487px; font:900 34px "Inter"; line-height:1; }
#sh-s { position:absolute; left:220px; top:532px; font:700 26px "Inter"; color:#8a93ad; line-height:1; }
#sh-ln { position:absolute; left:130px; top:585px; width:820px; border-top:2px solid rgba(255,255,255,.08); }
#sh-m1 { position:absolute; right:130px; top:630px; max-width:620px; padding:24px 30px; border-radius:28px 28px 6px 28px; background:#2f6bff; font:700 36px "Inter"; line-height:1.3; }
#sh-m2 { position:absolute; left:130px; top:880px; max-width:520px; padding:22px 30px; border-radius:28px 28px 28px 6px; background:#1d2948; font:700 36px "Inter"; line-height:1.3; }
#sh-m2 small { display:block; font:900 28px "Inter"; color:#5b8cff; letter-spacing:2px; }
#sh-p { top:1130px; }
""", html='<div class="kick">ADA FAMILY SIMPAN ASB?</div>' + glass("sh-card", 90, 440, 900, 620)
    + '<div id="sh-av">F</div><div id="sh-t">Group Family</div><div id="sh-s">Mak, Abah, Along, Angah</div><div id="sh-ln"></div>'
    '<div id="sh-m1">Dividen ASB 6 sen tahun ni. Jangan transaksi 26–31 Dis tau</div>'
    '<div id="sh-m2"><small>MAK</small>Ok, terima kasih!</div>'
    '<div class="c" id="sh-p"><span class="pill pw" style="font-size:38px;padding:24px 50px">SHARE KAT FAMILY ↓</span></div>',
js=rise("#sh-card", .05, 60, .4)
   + hide("#sh-m1") + f'tl.fromTo("#sh-m1",{{opacity:0,y:30,scale:.9}},{{opacity:1,y:0,scale:1,duration:.3,ease:"back.out(1.8)"}},{L("share", t_ada) + .3:.2f});\n'
   + hide("#sh-m2") + f'tl.fromTo("#sh-m2",{{opacity:0,y:30,scale:.9}},{{opacity:1,y:0,scale:1,duration:.3,ease:"back.out(1.8)"}},{L("share", t_share) - .3:.2f});\n'
   + hide("#sh-p") + pop("#sh-p", L("share", VO_LEN) + .1, 1.5, .35)
   + f'tl.fromTo("#sh-p",{{scale:1}},{{scale:1.06,duration:.45,yoyo:true,repeat:2,ease:"sine.inOut"}},{L("share", VO_LEN) + .6:.2f});\n')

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
KEY_RED = {"Tujuh", "tahun", "tunggu,", "lewat,", "26", "31", "Disember,", "dibeku."}
KEY_BLUE = {"tembus", "enam", "sen.", "18", "Enam", "seunit,", "suku", "11.3", "bilion", "12", "juta", "600", "3", "myASNB.", "Januari", "Share", "peratus", "dua peratus"}
def color(w):
    t, s = w["text"], w["start"]
    if t in ("tahun", "tunggu,", "Tujuh") and s > 2: return None
    if t in ("ribu", "ringgit", "setahun.") and s < 7: return BLUE2
    if t in ("ringgit.",) and 17 < s < 19: return BLUE2
    if t in ("ribu.",) and 20 < s < 21: return BLUE2
    if t in ("tak", "dapat", "penuh.") and 25 < s < 27: return RED
    if t == "dua" and 28 < s < 29.5: return BLUE2
    if t == "1" and 36 < s < 37: return BLUE2
    if t == "sen" and 8 < s < 9.5: return BLUE2
    return RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("18", "ribu"), ("ribu", "ringgit"), ("dua", "peratus"), ("11.3", "bilion"), ("12", "juta"), ("pemegang", "unit."), ("1", "Januari"), ("baki", "minimum")}
def split_bal(ws):
    if ln(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(ln(ws[:k]), ln(ws[k:])) + (40 if (ws[k-1]["text"], ws[k]["text"]) in NOBREAK else 0) + (12 if ws[k]["text"].lower().strip(",.") in ("ini", "pun", "lagi", "je") else 0) + (8 if ws[k-1]["text"].lower() in ("di", "ke", "dan", "yang", "kat", "untuk", "daripada", "kepada", "pada", "ini") else 0))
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
        if w["text"].endswith(",") and w["text"] != "penuh,": clauses.append(c); c = []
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
RED_ON = [(t_tunggu, .45), (t_tembus, 0), (t_lewat, .6), (C_BAND, 0), (t_26, .6), (C_SHARE, .2)]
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
  <div id="topbar"><i></i>ASB 2026 · DUIT KITA</div>
  <div class="clk" id="clk-a"><i></i>6.00 SEN</div>
  <div class="clk" id="clk-c"><i></i>BEKU 26–31 DIS</div>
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
{red_js}tl.set("#clk-a",{{opacity:0,scale:1}},0);
tl.set("#clk-c",{{opacity:0,scale:1}},0);
tl.fromTo("#clk-a",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{t_tembus + .1:.2f});
tl.to("#clk-a",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},{t_seunit:.2f});
tl.to("#clk-a",{{opacity:0,duration:.1}},{t_26:.2f});
tl.fromTo("#clk-c",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{t_26 + .05:.2f});
tl.to("#clk-c",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},{t_beku:.2f});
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
