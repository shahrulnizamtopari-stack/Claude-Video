#!/usr/bin/env python3
"""Build index.html + compositions/*.html for umno-16hari-video ("16 Hari"), MERAH BIRU look.
Builder pattern from siasatan-video/tools/build.py. Beat times come from the transcript with T("phrase").
"""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                               os.path.join(ROOT, "assets", "voiceover.mp3")], capture_output=True, text=True).stdout)
TOTAL = round(VO_LEN + 2.4, 2)

# ------------------------------------------------------------------ transcript + word lookup
words = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
words = words.get("words", words) if isinstance(words, dict) else words
RAW = [dict(text=w["text"].strip(), start=w["start"], end=w["end"]) for w in words if w["text"].strip()]
FIX = {"agong": "Agong", "amno": "UMNO", "sing,": "seen,", "Desember": "Disember", "baginda": "Baginda", "bertahta": "bertakhta",
       "Gani": "Ghani", "perlembagaan": "Perlembagaan", "raja": "Raja"}
for w in RAW:
    for a, b in FIX.items(): w["text"] = w["text"].replace(a, b)
RAW[3]["text"], RAW[4]["text"] = "ke,", "seorang"          # "Wajar ke, seorang Agong ..."
for k, w in enumerate(RAW):
    if w["text"] == "kasih": w["text"] = "kasih,"
def fix_at(phrase, k, text):                               # punctuation: words phrase[0..], change word k
    ps = phrase.split()
    for i in range(len(RAW)):
        if [w["text"] for w in RAW[i:i + len(ps)]] == ps: RAW[i + k]["text"] = text; return
    raise SystemExit("fix_at: " + phrase)
fix_at("seorang Raja,", 1, "Raja."); fix_at("Dan ini UMNO?", 2, "UMNO."); fix_at("Raja kita selamat", 1, "kita,"); fix_at("Kita diajar bila", 1, "diajar,")
fix_at("Raja bertitah kita", 1, "bertitah,"); fix_at("ikut Perlembagaan,", 1, "Perlembagaan."); fix_at("perhimpunan khas yang", 0, "Perhimpunan"); fix_at("berdiri tegak menyanyi.", 1, "tegak,")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
TOK = [norm(w["text"]) for w in RAW]
def T(phrase, after=0.0, end=False):
    ps = [norm(p) for p in phrase.split()]
    for i in range(len(TOK) - len(ps) + 1):
        if RAW[i]["start"] + 1e-6 < after: continue
        if all(TOK[i + k].startswith(p) for k, p in enumerate(ps)):
            return RAW[i + len(ps) - 1]["end"] if end else RAW[i]["start"]
    raise SystemExit(f"phrase not found: {phrase!r} after {after}")

IDS = ["hook", "seen", "titah", "kad", "jawab", "kalendar", "sekolah", "lirik", "junjung", "umno", "hujah", "johari", "boleh", "akhir"]
CUTS = [0.0] + [T(p, a) - 0.1 for p, a in [("ini bukan", 0), ("ini titah", 6), ("24 disember", 0), ("dan jawapan", 0), ("keputusan parti", 0),
        ("sedangkan", 0), ("raja kita", 28), ("kita diajar", 0), ("dan ini", 36), ("umno kata", 0), ("tapi johari", 0), ("kalau dia", 0), ("jawab dengan", 0)]] + [TOTAL]
SCENES = [(i, round(CUTS[k], 3), round(CUTS[k + 1] - CUTS[k], 3)) for k, i in enumerate(IDS)]
ST = {sid: st for sid, st, _ in SCENES}; DU = {sid: d for sid, _, d in SCENES}
def L(sid, t): return round(max(0.02, t - ST[sid]), 3)

BLUE, BLUE2, RED, INK, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"

BASE_CSS = r"""
#root { position:absolute; inset:0; color:#eef0ff; font-family:"Inter",sans-serif; }
#root .cam { position:absolute; inset:0; }
#root .kick { position:absolute; left:0; right:0; top:318px; text-align:center; font:900 28px "Inter"; line-height:1; letter-spacing:9px; color:#8a93ad; }
#root .c { position:absolute; left:0; right:0; text-align:center; }
#root .big { font-family:"Inter"; font-weight:900; line-height:1; }
#root .pill { display:inline-block; font:900 30px "Inter"; line-height:1; letter-spacing:2px; color:#fff; padding:20px 38px; border-radius:60px; white-space:nowrap; }
#root .pb { background:#2f6bff; box-shadow:0 0 48px rgba(47,107,255,.55); }
#root .pr { background:#e5484d; box-shadow:0 0 48px rgba(229,72,77,.5); }
#root .pw { background:#fff; color:#0a0f1f; box-shadow:0 0 40px rgba(255,255,255,.36); }
#root .glass { position:absolute; background:rgba(14,18,32,.82); border:2px solid rgba(255,255,255,.09); border-radius:32px; box-shadow:0 24px 70px rgba(0,0,0,.45); }
#root .note { position:absolute; left:0; right:0; text-align:center; font:700 28px "Inter"; line-height:1.2; color:#8a93ad; letter-spacing:.5px; }
#root .por { position:absolute; border-radius:50%; overflow:hidden; background:#1d2948; }
#root .por img { width:100%; height:100%; object-fit:cover; filter:grayscale(1) contrast(1.08) brightness(1.05); }
#root .palace { position:absolute; left:0; top:560px; width:1080px; height:840px; background-size:cover; background-position:50% 50%; background-image:url(../assets/photos/istana-kubah.jpg);
  filter:grayscale(1) contrast(1.25) brightness(1.15); -webkit-mask-image:linear-gradient(transparent,#000 35%,#000 60%,transparent); mask-image:linear-gradient(transparent,#000 35%,#000 60%,transparent); }
#root .palace-t { position:absolute; left:0; top:560px; width:1080px; height:840px; background:radial-gradient(ellipse 60% 50% at 50% 50%,rgba(47,107,255,.34),transparent 75%); }
"""

def count_js(sel, a, b, t, d, fmt, ease="power2.out"):
    return (f'{{const el=document.querySelector("{sel}");const o={{v:{a}}};'
            f'tl.fromTo(o,{{v:{a}}},{{v:{b},duration:{d},ease:"{ease}",onUpdate:()=>{{const v=o.v;el.textContent={fmt};}}}},{t});}}\n')
def hide(sel): return f'tl.set("{sel}",{{opacity:0}},0);'
def pop(sel, t, s=1.35, d=.32):
    return hide(sel) + f'tl.fromTo("{sel}",{{opacity:0,scale:{s}}},{{opacity:1,scale:1,duration:{d},ease:"back.out(2.2)"}},{t:.3f});\n'
def slam(sel, t, s=2.4, d=.2):
    return hide(sel) + f'tl.fromTo("{sel}",{{opacity:0,scale:{s}}},{{opacity:1,scale:1,duration:{d},ease:"power4.in"}},{max(.02, t - .08):.3f});\n'
def rise(sel, t, y=60, d=.45):
    return hide(sel) + f'tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"power3.out"}},{t:.3f});\n'
def to(sel, props, t): return f'tl.to("{sel}",{{{props}}},{t:.3f});\n'

# ---- people seen from behind (backlit silhouettes), origin = feet centre, ~430 px tall
def person(pid, x, y, s, kind, body="#0a1230", rim="#5b8cff"):
    if kind == "girl":       # tudung
        head = '<path d="M-44 -330 C-50 -400 -28 -432 0 -432 C28 -432 50 -400 44 -330 C62 -290 70 -262 72 -236 L-72 -236 C-70 -262 -62 -290 -44 -330Z"/>'
        torso = '<path d="M-72 -262 C-86 -180 -88 -60 -92 0 L92 0 C88 -60 86 -180 72 -262Z"/>'
    else:                    # songkok
        head = ('<rect x="-15" y="-316" width="30" height="34" stroke="none"/><path d="M-37 -372 C-37 -324 -20 -306 0 -306 C20 -306 37 -324 37 -372Z"/><path d="M-41 -368 L-37 -426 C-20 -436 20 -436 37 -426 L41 -368Z"/>')
        torso = '<path d="M-20 -292 C-58 -286 -80 -272 -84 -240 L-88 -92 L-66 -92 L-62 0 L-6 0 L0 -96 L6 0 L62 0 L66 -92 L88 -92 L84 -240 C80 -272 58 -286 20 -292Z"/>'
    return (f'<g transform="translate({x} {y}) scale({s})"><g id="{pid}" fill="{body}" stroke="{rim}" stroke-width="{2.6/s:.1f}" stroke-linejoin="round">{torso}<g id="{pid}-h">{head}</g></g></g>')

S = {}
# ------------------------------------------------------------------ 01 HOOK (frame 0 = thumbnail)
ticks = "".join(f'<rect id="hk-t{i}" x="{86 + i*57.5:.1f}" y="0" width="44" height="16" rx="8" fill="#2a3350"/>' for i in range(16))
S["hook"] = dict(css=r"""
#hk-n { top:350px; font-size:520px; letter-spacing:-30px; text-indent:-30px; text-shadow:0 0 120px rgba(229,72,77,.55); }
#hk-h { top:850px; font-size:120px; letter-spacing:18px; text-indent:18px; }
#hk-bar { position:absolute; left:0; top:1012px; }
#hk-q { top:1090px; } #hk-m { top:1240px; }
""", html=f"""
<div class="palace" id="hk-pal" style="opacity:.42" data-layout-ignore></div>
<div class="kick">TITAH AGONG · KEPUTUSAN UMNO</div>
<div class="c big" id="hk-n">16</div><div class="c big" id="hk-h">HARI</div>
<svg id="hk-bar" width="1080" height="16" viewBox="0 0 1080 16">{ticks}</svg>
<div class="c" id="hk-q"><span class="pill pr" style="font-size:54px;padding:26px 58px">WAJAR KE?</span></div>
<div class="c" id="hk-m"><span class="pill pw" style="font-size:32px">AGONG DIBIARKAN MENUNGGU?</span></div>
""", js='tl.fromTo("#hk-n",{scale:1.12},{scale:1,duration:.22,ease:"power4.in"},0.02);\n'
    + 'tl.to("#hk-pal",{scale:1.12,duration:4.3,ease:"none"},0);\n'
    + "".join(f'tl.to("#hk-t{i}",{{fill:"{RED}",duration:.08}},{0.25 + i*.235:.3f});' for i in range(16))
    + pop("#hk-q", T("wajar"), 1.8) + pop("#hk-m", T("dibiarkan"), 1.5)
    + to("#hk-n", f'color:"{RED}",duration:.3', T("menunggu")) + to("#hk-q", 'scale:1.08,duration:.16,yoyo:true,repeat:1', T("tu", 3.9)))

# ------------------------------------------------------------------ 02 SEEN
t_seen = T("seen"); t_bila = T("bila senang")
S["seen"] = dict(css=r"""
#sn-b1,#sn-b2,#sn-b3 { position:absolute; font:700 42px "Inter"; line-height:1.3; padding:30px 38px; border-radius:34px; }
#sn-b1 { right:110px; top:600px; background:#2f6bff; border-bottom-right-radius:8px; }
#sn-b2 { right:110px; top:730px; background:#2f6bff; border-bottom-right-radius:8px; }
#sn-s { position:absolute; right:120px; top:856px; font:900 34px "Inter"; line-height:1; color:#5b8cff; letter-spacing:1px; }
#sn-b3 { left:110px; top:930px; background:#1b2340; border-bottom-left-radius:8px; color:#8a93ad; }
#sn-p { top:1150px; }
""", html="""
<div class="kick">INI BUKAN…</div>
<div class="glass" style="left:60px;top:390px;width:960px;height:700px"></div>
<div style="position:absolute;left:110px;top:430px;width:92px;height:92px;border-radius:50%;background:#26304f;font:900 44px Inter;line-height:92px;text-align:center">K</div>
<div style="position:absolute;left:230px;top:436px;font:900 40px Inter;line-height:1">Kawan</div>
<div style="position:absolute;left:230px;top:490px;font:700 28px Inter;line-height:1;color:#8a93ad">dalam talian</div>
<div id="sn-b1">Bro, esok jadi tak?</div><div id="sn-b2">Balas la…</div>
<div id="sn-s">✓✓ SEEN</div><div id="sn-b3">nanti aku balas</div>
<div class="c" id="sn-p"><span class="pill pw">BALAS BILA SENANG</span></div>
""", js=rise("#sn-b1", .2, 40, .25) + rise("#sn-b2", L("seen", T("whatsapp")), 40, .25) + pop("#sn-s", L("seen", t_seen), 1.6)
    + rise("#sn-b3", L("seen", T("balas")), 40, .25) + pop("#sn-p", L("seen", t_bila), 1.5))

# ------------------------------------------------------------------ 03 TITAH
S["titah"] = dict(css=r"""
#ti-t { top:560px; font-size:290px; letter-spacing:-12px; text-shadow:0 0 130px rgba(47,107,255,.9); }
#ti-r { top:900px; }
""", html="""
<div class="palace" id="ti-pal" style="top:760px;opacity:.85" data-layout-ignore></div><div class="palace-t" style="top:760px" data-layout-ignore></div>
<div class="c big" id="ti-t">TITAH</div>
<div class="c" id="ti-r"><span class="pill pb" style="font-size:44px;padding:24px 50px">SEORANG RAJA</span></div>
""", js='tl.fromTo("#ti-pal",{scale:1},{scale:1.14,duration:2.2,ease:"none"},0);\n' + slam("#ti-t", L("titah", T("titah", 8)), 3)
    + to("#ti-t", 'scale:1.06,duration:.14,yoyo:true,repeat:1', L("titah", T("titah", 9.2))) + pop("#ti-r", L("titah", T("seorang raja")), 1.7))

# ------------------------------------------------------------------ 04 KAD TITAH
hl = lambda i, t: f'<span class="hl" id="kd-h{i}">{t}</span>'
S["kad"] = dict(css=r"""
#kd-d { top:560px; font-size:330px; letter-spacing:-16px; } #kd-m { top:890px; font-size:80px; letter-spacing:14px; text-indent:14px; color:#5b8cff; }
#kd-card { position:absolute; inset:0; }
#kd-q { position:absolute; left:120px; top:560px; width:840px; font:900 57px "Inter"; line-height:1.3; letter-spacing:-1px; }
#kd-src { position:absolute; left:120px; top:1010px; font:700 28px "Inter"; line-height:1.35; color:#8a93ad; }
#root .hl { background-image:linear-gradient(#2f6bff,#2f6bff); background-repeat:no-repeat; background-size:0% 100%; border-radius:10px; padding:0 8px; margin:0 -8px; }
#kd-p { top:1190px; }
""", html=f"""
<div class="kick">KENYATAAN ISTANA NEGARA</div>
<div class="c big" id="kd-d">24</div><div class="c big" id="kd-m">DISEMBER</div>
<div id="kd-card"><div class="glass" style="left:60px;top:400px;width:960px;height:730px;border-color:rgba(91,140,255,.55);box-shadow:0 0 90px rgba(47,107,255,.3)"></div>
<div style="position:absolute;left:112px;top:430px;font:900 190px Inter;line-height:1;color:{BLUE2}">“</div>
<div id="kd-q">Seri Paduka Baginda menitahkan {hl(0, "semua menteri")} dan timbalan menteri untuk {hl(1, "kekal")} dalam pentadbiran kerajaan persekutuan</div>
<div id="kd-src">Kenyataan Istana Negara, 24 Dis 2026<br>dipetik Malaysiakini</div></div>
<div class="c" id="kd-p"><span class="pill pb" style="font-size:36px">DEMI KESTABILAN NEGARA</span></div>
""", js=slam("#kd-d", .12, 1.8) + pop("#kd-m", L("kad", T("disember")), 1.4)
    + to("#kd-d", 'opacity:0,y:-120,duration:.22', L("kad", T("titah baginda")) - .2) + to("#kd-m", 'opacity:0,y:-120,duration:.22', L("kad", T("titah baginda")) - .2)
    + rise("#kd-card", L("kad", T("titah baginda")) - .02, 90, .4)
    + to("#kd-h0", 'backgroundSize:"100% 100%",duration:.4,ease:"power2.out"', L("kad", T("semua menteri")))
    + to("#kd-h1", 'backgroundSize:"100% 100%",duration:.25,ease:"power2.out"', L("kad", T("kekal bertugas")))
    + pop("#kd-p", L("kad", T("kestabilan")), 1.5))

# ------------------------------------------------------------------ 05 JAWAPAN UMNO
t_tk = T("terima kasih"); t_lep = T("dilepaskan")
S["jawab"] = dict(css=r"""
#root .rw { position:absolute; inset:0; } #root .ic { position:absolute; left:110px; width:110px; height:110px; border-radius:50%; box-shadow:0 0 0 5px #fff; font:900 60px "Inter"; line-height:110px; text-align:center; }
#root .rt { position:absolute; left:260px; font:900 56px "Inter"; line-height:1.12; letter-spacing:-1px; }
#jw-st { position:absolute; left:0; right:0; top:1070px; text-align:center; }
#jw-st span { display:inline-block; font:900 92px "Inter"; line-height:1; letter-spacing:2px; color:#e5484d; border:9px solid #e5484d; border-radius:22px; padding:22px 40px; background:rgba(10,8,14,.86); }
""", html=f"""
<div class="kick">JAWAPAN UMNO · 24 DISEMBER</div>
<div class="rw" id="jw-a"><div class="glass" style="left:60px;top:410px;width:960px;height:270px"></div><div class="ic" style="top:490px;background:{BLUE}">✓</div><div class="rt" style="top:482px">Terima kasih<br>atas titah Tuanku</div></div>
<div class="rw" id="jw-b"><div class="glass" style="left:60px;top:720px;width:960px;height:270px;border-color:rgba(229,72,77,.6)"></div><div class="ic" style="top:800px;background:{RED}">✕</div><div class="rt" style="top:792px">Peletakan jawatan<br>tetap berkuat kuasa</div></div>
<div id="jw-st"><span>DILEPASKAN</span></div>
""", js=hide("#jw-a") + f'tl.fromTo("#jw-a",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},{L("jawab", t_tk) - .1:.3f});\n'
    + hide("#jw-b") + f'tl.fromTo("#jw-b",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},{L("jawab", T("tapi jawatan")) - .05:.3f});\n'
    + to("#jw-a", 'opacity:.35,duration:.3', L("jawab", T("tapi jawatan")))
    + hide("#jw-st") + f'tl.fromTo("#jw-st",{{opacity:0,scale:2.4,rotation:-12}},{{opacity:1,scale:1,rotation:-5,duration:.2,ease:"power4.in"}},{L("jawab", t_lep):.3f});\n')

# ------------------------------------------------------------------ 06 KALENDAR (24 Dis = Khamis ... 9 Jan = Sabtu)
days = [(21 + i, 12) if 21 + i <= 31 else (21 + i - 31, 1) for i in range(21)]
cells, cjs, k = "", "", 0
t_cal0, t_cal1 = L("kalendar", T("keputusan parti")) + .25, L("kalendar", T("januari")) + .1
for i, (d, m) in enumerate(days):
    x, y = 66 + (i % 7) * 137, 470 + (i // 7) * 190
    inr = 4 <= i <= 19
    cls = "bl" if i == 3 else "in" if inr else "out"
    if i <= 19 or True:
        cells += f'<div class="cl {cls}" id="kl-{i}" style="left:{x}px;top:{y}px"><b>{d}</b><i>{"DIS" if m == 12 else "JAN"}</i></div>'
    if inr:
        t = t_cal0 + (t_cal1 - t_cal0) * k / 15
        cjs += f'tl.to("#kl-{i}",{{backgroundColor:"{RED}",color:"#fff",duration:.1}},{t:.3f});tl.fromTo("#kl-{i}",{{scale:1}},{{scale:1.12,duration:.07,yoyo:true,repeat:1}},{t:.3f});\n'; k += 1
assert k == 16
t16 = T("16 hari", 24)
S["kalendar"] = dict(css=r"""
#root .cl { position:absolute; width:126px; height:172px; border-radius:22px; background:#141b33; color:#8a93ad; text-align:center; }
#root .cl b { display:block; font:900 58px "Inter"; line-height:1; margin-top:38px; } #root .cl i { display:block; font:900 28px "Inter"; font-style:normal; line-height:1; margin-top:14px; letter-spacing:2px; }
#root .cl.out { opacity:.28; } #root .cl.bl { background:#2f6bff; color:#fff; box-shadow:0 0 50px rgba(47,107,255,.7); }
#kl-lab { position:absolute; left:66px; width:948px; top:412px; font:900 28px "Inter"; line-height:1; color:#5b8cff; letter-spacing:4px; text-align:center; }
#kl-p { top:1090px; } #kl-cnt { top:1190px; font-size:150px; letter-spacing:-5px; }
#kl-dim { position:absolute; inset:0; background:rgba(3,4,8,.86); } #kl-big { top:560px; font-size:430px; letter-spacing:-22px; text-indent:-22px; color:#e5484d; text-shadow:0 0 140px rgba(229,72,77,.7); } #kl-hari { top:1000px; font-size:130px; letter-spacing:20px; text-indent:20px; }
""", html=f"""
<div class="kick">BILA UMNO PUTUSKAN?</div><div id="kl-lab">24 DIS: TITAH</div>
{cells}
<div class="c" id="kl-p"><span class="pill pr" style="font-size:36px">9 JANUARI: PERHIMPUNAN KHAS</span></div>
<div id="kl-dim" data-layout-ignore></div><div class="c big" id="kl-big">16</div><div class="c big" id="kl-hari">HARI</div>
""", js=cjs + pop("#kl-p", L("kalendar", T("9 januari")), 1.5)
    + hide("#kl-dim") + to("#kl-dim", 'opacity:1,duration:.12', L("kalendar", t16) - .12) + slam("#kl-big", L("kalendar", t16), 2.6) + pop("#kl-hari", L("kalendar", T("hari", t16)), 1.5))

# ------------------------------------------------------------------ 07 SEKOLAH
back = [("girl", 150), ("boy", 345), ("girl", 540), ("boy", 735), ("girl", 930)]
front = [("boy", 40), ("girl", 290), ("boy", 540), ("girl", 790), ("boy", 1040)]
def crowd(pfx, y=1420):
    return "".join(person(f"{pfx}-b{i}", x, y - 90, .92, kd, "#0d1738", "#2f57c4") for i, (kd, x) in enumerate(back)) + \
           "".join(person(f"{pfx}-f{i}", x, y, 1.18, kd, "#060a1a", "#8fb0ff") for i, (kd, x) in enumerate(front))
LIGHT = '<div class="lt" data-layout-ignore></div>'
SCSS = r"""
#root .lt { position:absolute; left:-60px; top:380px; width:1200px; height:1040px; background:radial-gradient(ellipse 52% 56% at 50% 46%,rgba(214,226,255,.62),rgba(91,140,255,.34) 38%,transparent 74%); }
#root .cr { position:absolute; left:0; top:0; -webkit-mask-image:linear-gradient(#000 1210px,transparent 1410px); mask-image:linear-gradient(#000 1210px,transparent 1410px); }
"""
S["sekolah"] = dict(css=SCSS + r"""
#sk-t1 { top:430px; font-size:76px; letter-spacing:-2px; } #sk-t2 { top:530px; font-size:118px; letter-spacing:-4px; }
""", html=f"""
<div class="kick">DARI BANGKU SEKOLAH LAGI</div>{LIGHT}
<div class="c big" id="sk-t1">KITA BERDIRI</div><div class="c big" id="sk-t2">TEGAK.</div>
<svg class="cr" id="sk-c" width="1080" height="1420" viewBox="0 0 1080 1420">{crowd("sk")}</svg>
""", js='tl.fromTo("#root .lt",{opacity:.25},{opacity:1,duration:3.6,ease:"sine.inOut"},0);\n'
    + f'tl.fromTo("#sk-c",{{y:170}},{{y:0,duration:{L("sekolah", T("tegak")):.2f},ease:"power2.out"}},0);\n'
    + "".join(f'tl.fromTo("#sk-{r}{i}",{{scaleY:.93}},{{scaleY:1,duration:.3,ease:"back.out(2)"}},{L("sekolah", T("berdiri", 28)) + i*.04:.3f});' for r in "bf" for i in range(5)) + "\n"
    + rise("#sk-t1", L("sekolah", T("berdiri", 28)), 40, .3) + pop("#sk-t2", L("sekolah", T("tegak")), 1.4))

# ------------------------------------------------------------------ 08 LIRIK
t_l = [T("raja kita", 28), T("selamat"), T("bertakhta")]
import random
random.seed(4)
dust = "".join(f'<circle id="lr-d{i}" cx="{random.randint(60,1020)}" cy="{random.randint(520,1380)}" r="{random.uniform(2,6):.1f}" fill="{random.choice(["#fff", "#5b8cff"])}" opacity="{random.uniform(.25,.8):.2f}"/>' for i in range(34))
S["lirik"] = dict(css=SCSS + r"""
#lr-1 { top:560px; font-size:140px; letter-spacing:-4px; } #lr-2 { top:745px; font-size:140px; letter-spacing:-4px; } #lr-3 { top:930px; font-size:158px; letter-spacing:-6px; }
#root .ly { color:#fff; text-shadow:0 0 70px rgba(140,175,255,.95); } #lr-dust { position:absolute; left:0; top:0; }
""", html=f"""
<div class="lt" style="opacity:.5" data-layout-ignore></div><svg id="lr-dust" width="1080" height="1420" viewBox="0 0 1080 1420" data-layout-ignore>{dust}</svg>
<div class="c big ly" id="lr-1">Raja kita,</div><div class="c big ly" id="lr-2">selamat</div><div class="c big ly" id="lr-3">bertakhta.</div>
""", js="".join(hide(f"#lr-{i+1}") + f'tl.fromTo("#lr-{i+1}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:.55,ease:"power2.out"}},{L("lirik", t) - .05:.3f});\n' for i, t in enumerate(t_l))
    + "".join(f'tl.fromTo("#lr-d{i}",{{y:0}},{{y:-{60 + i*7 % 130},duration:2.7,ease:"none"}},0);' for i in range(34)) + "\n")

# ------------------------------------------------------------------ 09 JUNJUNG
S["junjung"] = dict(css=SCSS + r"""
#jj-1 { top:440px; } #jj-2 { top:560px; font-size:92px; letter-spacing:-3px; } #jj-3 { top:660px; font-size:176px; letter-spacing:-8px; text-shadow:0 0 90px rgba(91,140,255,.95); }
""", html=f"""
<div class="kick">KITA DIAJAR</div>{LIGHT}
<svg class="cr" id="jj-c" width="1080" height="1420" viewBox="0 0 1080 1420">{crowd("jj")}</svg>
<div class="c" id="jj-1"><span class="pill pb" style="font-size:40px">BILA RAJA BERTITAH</span></div>
<div class="c big" id="jj-2">KITA</div><div class="c big" id="jj-3">JUNJUNG.</div>
""", js='tl.fromTo("#root .lt",{opacity:.55},{opacity:1,duration:2.4},0);\n' + pop("#jj-1", L("junjung", T("bila raja")), 1.4)
    + 'tl.to("#jj-c",{y:14,scale:1.02,duration:3.2,ease:"none"},0);\n'
    + "".join(f'tl.to("#jj-{r}{i}-h",{{y:20,duration:.6,ease:"sine.inOut"}},{L("junjung", T("bertitah")) + i*.05:.3f});' for r in "bf" for i in range(5)) + "\n"
    + rise("#jj-2", L("junjung", T("kita junjung")), 40, .3) + slam("#jj-3", L("junjung", T("junjung")), 1.7, .22))

# ------------------------------------------------------------------ 10 UMNO
t_mp = T("mempertahankan")
S["umno"] = dict(css=r"""
#um-1 { top:440px; font-size:310px; letter-spacing:-14px; } #um-2 { top:800px; font-size:50px; letter-spacing:6px; color:#8a93ad; }
#um-3 { top:890px; } #um-3 span { display:inline-block; position:relative; font:900 84px "Inter"; line-height:1; letter-spacing:-3px; padding:26px 34px; }
#um-3 i { position:absolute; inset:0; background:#2f6bff; border-radius:20px; transform-origin:0 50%; box-shadow:0 0 70px rgba(47,107,255,.6); } #um-3 b { position:relative; font-weight:900; }
#um-4 { top:1060px; font-size:230px; letter-spacing:-8px; text-shadow:0 0 110px rgba(47,107,255,.9); }
""", html="""
<div class="kick">DAN INI</div><div class="c big" id="um-1">UMNO</div>
<div class="c big" id="um-2">BERDIRI ATAS NAMA</div>
<div class="c" id="um-3"><span><i id="um-bar"></i><b>MEMPERTAHANKAN</b></span></div><div class="c big" id="um-4">RAJA</div>
""", js=slam("#um-1", L("umno", T("umno", 37)), 2.2) + rise("#um-2", L("umno", T("berdiri", 39)), 40, .3)
    + hide("#um-3") + f'tl.set("#um-3",{{opacity:1}},{L("umno", t_mp) - .04:.3f});tl.fromTo("#um-bar",{{scaleX:0}},{{scaleX:1,duration:.55,ease:"power2.out"}},{L("umno", t_mp) - .04:.3f});\n'
    + slam("#um-4", L("umno", T("raja", 40.5)) - .1, 1.8, .16))

# ------------------------------------------------------------------ 11 HUJAH UMNO
hj = [("Perkara 43(5) dan 43A(3)", "Peletakan jawatan menteri dan<br>timbalan berkuat kuasa", T("ikut perlembagaan")),
      ("9 JAN 2027", "Perhimpunan Agung Khas<br>tentukan dasar parti", T("perhimpunan khas"))]
S["hujah"] = dict(css=r"""
#root .hn { position:absolute; left:112px; font:900 54px "Inter"; line-height:1; letter-spacing:-1px; color:#fff; } #root .hs { position:absolute; left:112px; font:700 46px "Inter"; line-height:1.3; color:#c3cae0; }
#hj-n { top:1140px; }
""", html='<div class="kick">HUJAH UMNO</div>' + "".join(
    f'<div id="hj-{i}" style="position:absolute;inset:0"><div class="glass" style="left:60px;top:{420 + i*350}px;width:960px;height:310px;border-color:rgba(255,255,255,.3)"></div>'
    f'<div class="hn" style="top:{476 + i*350}px">{a}</div><div class="hs" style="top:{562 + i*350}px">{b}</div></div>' for i, (a, b, _) in enumerate(hj))
    + '<div class="note" id="hj-n">Kenyataan Setiausaha Agung UMNO, 24 Dis 2026</div>',
js="".join(hide(f"#hj-{i}") + f'tl.fromTo("#hj-{i}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},{(L("hujah", t) - .1 if i else .12):.3f});\n' for i, (_, _, t) in enumerate(hj))
   + rise("#hj-n", .6, 20, .3))

# ------------------------------------------------------------------ chairs (rows run off both edges: no head count implied)
def chair(cid, x, y, s, lit=False):
    f, st = (BLUE, "#fff") if lit else ("#10172e", "#3a4670")
    return (f'<g transform="translate({x} {y}) scale({s})"><g id="{cid}" fill="{f}" stroke="{st}" stroke-width="5" stroke-linejoin="round">'
            '<path d="M-62 60 L-50 170 M62 60 L50 170" fill="none" stroke-width="12" stroke-linecap="round"/><path d="M-58 -150 C-58 -186 58 -186 58 -150 L52 14 L-52 14Z"/><path d="M-76 10 L76 10 L70 62 L-70 62Z"/></g></g>')
def chairs(pfx, y0=0):
    return "".join(chair(f"{pfx}-r{r}-{i}", x, y0 + 200 + r * 250, .95 + r * .12) for r in range(2) for i, x in enumerate([20 + r * -110 + j * (185 + r * 25) for j in range(7)]))

# ------------------------------------------------------------------ 12 JOHARI
HAS = os.path.exists(os.path.join(ROOT, "assets", "photos", "johari-sq.jpg"))
FACE = ('<img src="../assets/photos/johari-sq.jpg">' if HAS else          # no licensed photo: the one lit chair, picked up again in the next scene
        f'<svg width="420" height="420" viewBox="0 0 420 420">{chair("jh-ch", 210, 214, 1.02, True)}</svg>')
t_x = T("dia tak"); t_hs = T("hari yang sama"); t_kk = T("kekal", 51)
S["johari"] = dict(css=r"""
#jh-por { left:330px; top:390px; width:420px; height:420px; box-shadow:0 0 0 11px #2f6bff,0 0 140px rgba(47,107,255,.55); }
#jh-n { top:850px; font-size:76px; letter-spacing:-2px; } #jh-r { top:946px; font:700 34px "Inter"; line-height:1.2; color:#8a93ad; }
#jh-16 { top:1030px; font-size:120px; letter-spacing:-4px; color:#8a93ad; } #jh-16 span { position:relative; display:inline-block; }
#jh-16 i { position:absolute; left:-18px; right:-18px; top:56px; height:14px; border-radius:7px; background:#e5484d; transform-origin:0 50%; }
#jh-s { top:1035px; } #jh-k { top:1135px; font-size:190px; letter-spacing:-6px; color:#fff; text-shadow:0 0 100px rgba(47,107,255,1); }
""", html=f"""
<div class="kick">ORANG UMNO JUGA</div>
<div class="por" id="jh-por">{FACE}</div>
<div class="c big" id="jh-n">JOHARI GHANI</div><div class="c" id="jh-r">Naib Presiden UMNO · Menteri (MITI)</div>
<div class="c big" id="jh-16"><span>16 HARI<i id="jh-ln"></i></span></div>
<div class="c" id="jh-s"><span class="pill pw" style="font-size:36px">HARI YANG SAMA · 24 DIS</span></div>
<div class="c big" id="jh-k">KEKAL</div>
""", js=pop("#jh-por", L("johari", T("johari")), 1.25) + rise("#jh-n", L("johari", T("johari")), 40, .3) + rise("#jh-r", L("johari", T("orang")), 30, .3)
    + pop("#jh-16", L("johari", T("16", 48)), 1.4) + f'tl.fromTo("#jh-ln",{{scaleX:0}},{{scaleX:1,duration:.25,ease:"power2.out"}},{L("johari", T("hari", 49)):.3f});\n'
    + to("#jh-16", 'opacity:0,y:-30,duration:.15', L("johari", t_hs) - .1) + pop("#jh-s", L("johari", t_hs) + .06, 1.4) + slam("#jh-k", L("johari", t_kk), 2.2))

# ------------------------------------------------------------------ 13 BOLEH
S["boleh"] = dict(css=r"""
#bl-1 { top:400px; font-size:132px; letter-spacing:-5px; color:#5b8cff; } #bl-2 { top:1200px; font-size:112px; letter-spacing:-4px; } #bl-c { position:absolute; left:0; top:555px; }
""", html=f"""
<div class="kick">SOALANNYA</div><div class="c big" id="bl-1">DIA BOLEH.</div>
<svg id="bl-c" width="1080" height="640" viewBox="0 0 1080 640">{chairs("bl", 0).replace(chair("bl-r0-3", 575, 200, .95), chair("bl-r0-3", 575, 200, .95, True))}</svg>
<div class="c big" id="bl-2">YANG LAIN?</div>
""", js=pop("#bl-1", L("boleh", T("boleh", 52)) - .05, 1.5) + slam("#bl-2", L("boleh", T("yang lain")), 1.9)
    + 'tl.fromTo("#bl-r0-3",{scale:1},{scale:1.12,duration:.2,yoyo:true,repeat:1},0.5);\n'
    + "".join(f'tl.to("#bl-r{r}-{i}",{{stroke:"{RED}",duration:.12}},{L("boleh", T("kenapa")) + i*.05 + r*.06:.3f});' for r in range(2) for i in range(7) if (r, i) != (0, 3)) + "\n")

# ------------------------------------------------------------------ 14 AKHIR
t_e = T("16 hari", 55); t_w = T("wajar", 57)
S["akhir"] = dict(css=r"""
#ak-n { top:360px; font-size:400px; letter-spacing:-22px; text-indent:-22px; color:#e5484d; text-shadow:0 0 130px rgba(229,72,77,.65); } #ak-h { top:745px; font-size:96px; letter-spacing:14px; text-indent:14px; }
#ak-w { top:905px; font-size:158px; letter-spacing:-8px; }
#ak-a { position:absolute; left:90px; width:430px; top:1110px; text-align:center; } #ak-b { position:absolute; left:560px; width:430px; top:1110px; text-align:center; }
#ak-a .pill,#ak-b .pill { display:block; font-size:40px; padding:30px 0; letter-spacing:0; } #ak-e { top:1250px; }
""", html="""
<div class="palace" id="ak-pal" style="top:700px;opacity:.3" data-layout-ignore></div>
<div class="kick">JAWAB DENGAN JUJUR</div>
<div class="c big" id="ak-n">16</div><div class="c big" id="ak-h">HARI</div><div class="c big" id="ak-w">WAJAR KE?</div>
<div id="ak-a"><span class="pill pb">WAJAR</span></div><div id="ak-b"><span class="pill pr">TAK WAJAR</span></div>
<div class="c" id="ak-e"><span class="pill pw">KOMEN DENGAN BERHEMAH ↓</span></div>
""", js='tl.fromTo("#ak-pal",{scale:1},{scale:1.12,duration:6,ease:"none"},0);\n' + slam("#ak-n", L("akhir", t_e), 2) + pop("#ak-h", L("akhir", T("hari", t_e)), 1.4)
    + slam("#ak-w", L("akhir", t_w), 2) + pop("#ak-a", L("akhir", VO_LEN) + .05, 1.4) + pop("#ak-b", L("akhir", VO_LEN) + .25, 1.4) + pop("#ak-e", L("akhir", VO_LEN) + .6, 1.4))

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
KEY_RED = {"16", "menunggu", "dilepaskan.", "9", "Januari.", "kenapa"}
KEY_BLUE = {"titah.", "Titah", "kekal", "kekal.", "kestabilan", "negara.", "Raja", "Raja,", "Raja.", "Baginda", "bertakhta.", "junjung.", "mempertahankan", "Johari", "Ghani"}
def color(w):
    t = w["text"]
    return RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("Johari", "Ghani"), ("9", "Januari."), ("16", "hari"), ("24", "Disember."), ("Raja", "kita"), ("perhimpunan", "khas"), ("hari", "yang"), ("bangku", "sekolah")}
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
OVERRIDE = {"Ya, UMNO kata ini ikut Perlembagaan.": ["Ya, UMNO kata", "ini ikut Perlembagaan."],
            "Kita diajar, bila Raja bertitah, kita junjung.": ["Kita diajar, bila Raja bertitah,", "kita junjung."],
            "Hari yang sama dia pilih untuk kekal.": ["Hari yang sama,", "dia pilih untuk kekal."],
            "Raja kita, selamat bertakhta.": ["Raja kita, selamat bertakhta."]}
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
RED_ON = [(0.01, .7), (ST["seen"], 0), (T("tapi jawatan"), .75), (ST["kalendar"], 1), (ST["sekolah"], 0), (ST["boleh"] + .7, .6), (t_e, .85)]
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
#clk-a {{ background:rgba(47,107,255,.16); border:2px solid rgba(91,140,255,.65); }} #clk-a i {{ background:#5b8cff; }}
#clk-b {{ background:rgba(229,72,77,.18); border:2px solid rgba(229,72,77,.75); opacity:0; }} #clk-b i {{ background:#e5484d; }}
#captions {{ z-index:15; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bg" data-layout-ignore></div>
  <div id="grid" data-layout-ignore></div>
  <div class="blob" id="b-blue" data-layout-ignore></div>
  <div class="blob" id="b-red" data-layout-ignore></div>
  <div id="topbar"><i></i>MALAYSIA 2026 · ISU SEMASA</div>
  <div class="clk" id="clk-a"><i></i>TITAH 24 DIS</div>
  <div class="clk" id="clk-b"><i></i>UMNO: 9 JAN</div>
{hosts}
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <div id="vig" data-layout-ignore></div>
  <audio id="vo" class="clip" src="assets/voiceover.mp3" data-start="0" data-duration="{VO_LEN:.2f}" data-track-index="4" data-volume="1"></audio>
  <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.5"></audio>
  <audio id="music" class="clip" src="assets/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="6" data-volume="0.34"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#b-blue",{{x:0,y:0}},{{x:260,y:-120,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
tl.fromTo("#b-red",{{x:0,y:0}},{{x:-220,y:160,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
{red_js}tl.set("#clk-a",{{opacity:1,scale:1}},0);
tl.set("#clk-b",{{opacity:0,scale:1}},0);
tl.to("#clk-a",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},0.3);
tl.to("#clk-a",{{opacity:0,duration:.1}},{ST["kalendar"]:.2f});
tl.fromTo("#clk-b",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{ST["kalendar"] + .05:.2f});
tl.to("#clk-b",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},{t16:.2f});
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
json.dump({"words": [[norm(w["text"]), w["start"], w["end"]] for w in RAW], "scenes": SCENES, "beats": {k: v for k, v in globals().items() if k.startswith("t") and isinstance(v, (int, float)) and not isinstance(v, bool)}, "total": TOTAL},
          open(os.path.join(ROOT, "assets", "beats.json"), "w"), indent=1)
print("TOTAL", TOTAL); print(SCENES); print("groups:", len(groups)); print(" | ".join(gtxt(g) for g in groups))
