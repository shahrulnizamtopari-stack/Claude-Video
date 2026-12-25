#!/usr/bin/env python3
"""Build index.html + compositions/*.html for had-umur-video ("Umur Kau Berapa?"), MERAH BIRU look.
Builder pattern from spm-menteri-video/tools/build.py. Beat times come from the transcript with T("phrase").
"""
import json, os, random, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                               os.path.join(ROOT, "assets", "voiceover.mp3")], capture_output=True, text=True).stdout)
TOTAL = round(VO_LEN + 2.6, 2)

# ------------------------------------------------------------------ transcript + word lookup
words = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
words = words.get("words", words) if isinstance(words, dict) else words
RAW = [dict(text=w["text"].strip(), start=w["start"], end=w["end"]) for w in words if w["text"].strip()]
FIX = {"account": "akaun", "berperengkat": "berperingkat", "March": "Mac", "isi.": "IC."}
for w in RAW:
    for a, b in FIX.items(): w["text"] = w["text"].replace(a, b)
def fix_at(phrase, k, text):                               # words phrase[0..], change word k
    ps = phrase.split()
    for i in range(len(RAW)):
        if [w["text"] for w in RAW[i:i + len(ps)]] == ps: RAW[i + k]["text"] = text; return
    raise SystemExit("fix_at: " + phrase)
k = next(i for i, w in enumerate(RAW) if w["text"] == "maaya."); m = RAW[k]["start"] + .3
RAW[k:k + 1] = [dict(text="mak", start=RAW[k]["start"], end=m), dict(text="ayah.", start=m, end=RAW[k]["end"])]
fix_at("Sebab hat umur", 1, "had"); fix_at("masuk, sahkan", 1, "“Sahkan"); fix_at("klik sini, jangan", 1, "sini”,"); fix_at("jangan klik, jangan", 2, "Jangan"); fix_at("jangan klik, Jangan", 1, "klik.")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
TOK = [norm(w["text"]) for w in RAW]
def T(phrase, after=0.0, end=False):
    ps = [norm(p) for p in phrase.split()]
    for i in range(len(TOK) - len(ps) + 1):
        if RAW[i]["start"] + 1e-6 < after: continue
        if all(TOK[i + k].startswith(p) for k, p in enumerate(ps)):
            return RAW[i + len(ps) - 1]["end"] if end else RAW[i]["start"]
    raise SystemExit(f"phrase not found: {phrase!r} after {after}")

IDS = ["umur", "baru", "ada", "minta", "palsu", "anak", "hilang", "cakap", "simpan", "kita", "akhir"]
CUTS = [0.0] + [T(p, a) - 0.1 for p, a in [("mulai 1", 0), ("habis tu", 0), ("kalau platform", 0), ("jadi", 0), ("dan ini", 0), ("jangan tunggu", 0), ("baru nak", 0), ("simpan", 0), ("sebab", 0), ("bawah 16", 50)]] + [TOTAL]
CUTS[7] = T("nak duduk") + .06                               # hold "HILANG" a little longer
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
def fromto(sel, a, b, t): return f'tl.fromTo("{sel}",{{{a}}},{{{b}}},{max(0, t):.3f});\n'
def put(sel, x, y, extra=""): return f'<div {sel} style="position:absolute;left:{x}px;top:{y}px;{extra}">'

# ---- shared drawings
LOCK = '<svg width="{w}" height="{w}" viewBox="-50 -50 100 100" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round"><path d="M-17 -6 V-18 C-17 -40 17 -40 17 -18 V-6"/><rect x="-27" y="-6" width="54" height="42" rx="9" fill="#fff" stroke="none"/></svg>'
CHECK = '<svg width="{w}" height="{w}" viewBox="-50 -50 100 100" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"><path d="M-22 2 L-6 18 L24 -16"/></svg>'
CROSS = '<svg width="{w}" height="{w}" viewBox="-50 -50 100 100" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round"><path d="M-19 -19 L19 19 M19 -19 L-19 19"/></svg>'
def ic(t, w): return t.replace("{w}", str(w))
GLYPH = {   # simplified white glyphs, no brand colours
 "TikTok": '<path d="M10 -58 V28 A26 26 0 1 1 -16 2" fill="none" stroke="#fff" stroke-width="18" stroke-linecap="round"/><path d="M10 -56 C12 -34 28 -20 48 -18" fill="none" stroke="#fff" stroke-width="18" stroke-linecap="round"/>',
 "Facebook": '<path d="M34 -56 H18 C-2 -56 -8 -42 -8 -24 V62 M-34 -4 H26" fill="none" stroke="#fff" stroke-width="20" stroke-linecap="butt"/>',
 "Instagram": '<g fill="none" stroke="#fff" stroke-width="13"><rect x="-54" y="-54" width="108" height="108" rx="32"/><circle r="25"/></g><circle cx="31" cy="-31" r="8" fill="#fff"/>',
 "YouTube": '<rect x="-66" y="-46" width="132" height="92" rx="26" fill="#fff"/><path d="M-17 -25 L28 0 L-17 25Z" fill="#16224a"/>'}
def app_icon(name, w): return (f'<svg width="{w}" height="{w}" viewBox="-100 -100 200 200" style="display:block"><rect x="-96" y="-96" width="192" height="192" rx="48" fill="#16224a" stroke="#5b8cff" stroke-width="5"/>{GLYPH[name]}</svg>')

def kid(pid, x, y, s, body="#0a1230", rim="#8fb0ff"):       # child from behind, feet at origin
    return (f'<g transform="translate({x} {y}) scale({s})"><g id="{pid}" fill="{body}" stroke="{rim}" stroke-width="{2.6/s:.1f}" stroke-linejoin="round">'
            '<path d="M-18 -200 C-50 -196 -66 -184 -70 -158 L-76 -70 L-54 -68 L-50 0 L-6 0 L0 -70 L6 0 L50 0 L54 -68 L76 -70 L70 -158 C66 -184 50 -196 18 -200Z"/>'
            f'<g id="{pid}-h"><rect x="-13" y="-222" width="26" height="28" stroke="none"/><path d="M-42 -262 C-46 -316 46 -316 42 -262 C40 -226 22 -212 0 -212 C-22 -212 -40 -226 -42 -262Z"/></g></g></g>')

# ---- phone with the age wheel (also used by the cover)
STEP = 118
def phone(p, top, nums):
    col = "".join(f'<div class="n" id="{p}-n{n}" style="top:{i*STEP}px">{n}</div>' for i, n in enumerate(nums))
    return f"""<div id="{p}-ph" style="position:absolute;left:240px;top:{top}px;width:600px;height:960px;border-radius:84px;background:#05070f;border:10px solid #2a3a6e;box-shadow:0 0 130px rgba(47,107,255,.42),0 40px 120px rgba(0,0,0,.7);overflow:hidden">
<div id="{p}-feed" style="position:absolute;inset:0;background:radial-gradient(ellipse 90% 60% at 50% 30%,#2347a8,#0c1838 60%,#070b18)"></div>
<div style="position:absolute;left:220px;top:26px;width:140px;height:34px;border-radius:20px;background:#05070f"></div>
<div style="position:absolute;left:42px;top:112px;width:496px;height:730px;border-radius:44px;background:#eef0ff"></div>
<div style="position:absolute;left:42px;top:160px;width:496px;text-align:center;font:900 50px 'Inter';line-height:1.1;letter-spacing:-1.5px;color:#0a0f1f">Berapa umur kau?</div>
<div id="{p}-hl" style="position:absolute;left:92px;top:{250+STEP}px;width:396px;height:{STEP}px;border-radius:30px;background:#2f6bff"></div>
<div class="{p}-win" style="position:absolute;left:92px;top:250px;width:396px;height:{STEP*3}px;overflow:hidden"><div id="{p}-col" style="position:absolute;left:0;top:0;width:396px">{col}</div></div>
<div id="{p}-bt" style="position:absolute;left:92px;top:680px;width:396px;height:100px;border-radius:50px;background:#0a0f1f;color:#fff;text-align:center;font:900 38px 'Inter';line-height:100px;letter-spacing:2px">SAHKAN</div>
<div id="{p}-off" style="position:absolute;inset:0;background:rgba(3,4,7,.9);opacity:0"></div>
</div>"""
WHEEL_CSS = '#root .n { position:absolute; left:0; width:396px; height:118px; text-align:center; font:900 92px "Inter"; line-height:118px; letter-spacing:-4px; color:#fff; mix-blend-mode:normal; }'

# ------------------------------------------------------------------ 01 UMUR (frame 0 = thumbnail)
NUMS = list(range(23, 11, -1))                              # 23 .. 12, wheel stops on 15
def ypos(n): return -(NUMS.index(n) - 1) * STEP
t_16 = T("16"); t_ttp = T("ditutup")
wjs = ""
for n in NUMS: wjs += f'tl.set("#um-n{n}",{{color:"{"#ffffff" if n == 18 else "#a9b3cc"}"}},0);'
a0, a1 = T("tanya") - .1, t_16 + .05
prev = 18; seq = [17, 16, 15]; tt = [T("tanya"), T("umur"), t_16]
for n, t in zip(seq, tt):
    wjs += f'tl.to("#um-col",{{y:{ypos(n)},duration:.26,ease:"back.out(1.6)"}},{t - .06:.3f});tl.to("#um-n{prev}",{{color:"#a9b3cc",duration:.12}},{t - .06:.3f});tl.to("#um-n{n}",{{color:"#ffffff",duration:.12}},{t:.3f});\n'; prev = n
S["umur"] = dict(css=WHEEL_CSS + r"""
#um-lk { position:absolute; left:390px; top:700px; width:300px; height:300px; }
#um-lk .r { position:absolute; inset:0; border-radius:50%; background:#e5484d; box-shadow:0 0 120px rgba(229,72,77,.75); } #um-lk svg { position:absolute; left:50px; top:46px; }
#um-t { top:1064px; font-size:66px; letter-spacing:-2px; } #um-b { position:absolute; left:0; right:0; top:1296px; text-align:center; }
""", html=f"""
<div class="kick">MULAI 1 JANUARI 2027</div>
{phone("um", 390, NUMS)}
<div id="um-lk"><div class="r"></div>{ic(LOCK, 200)}</div>
<div class="c big" id="um-t">BOLEH DITUTUP</div>
<div id="um-b"><span class="pill pr" style="font-size:44px;padding:26px 54px">BAWAH 16</span></div>
""", js=f'tl.set("#um-col",{{y:{ypos(18)}}},0);\n' + wjs + to("#um-hl", f'backgroundColor:"{RED}",duration:.16', t_16)
    + pop("#um-b", T("bawah 16") + .1, 1.6) + to("#um-off", 'opacity:1,duration:.2', T("boleh ditutup") - .08)
    + slam("#um-lk", t_ttp - .02, 2) + rise("#um-t", T("boleh ditutup") + .02, 30, .2) + to("#um-ph", 'x:7,duration:.05,yoyo:true,repeat:5', t_ttp))

# ------------------------------------------------------------------ 02 AKAUN BARU
APPS = ["TikTok", "Facebook", "Instagram", "YouTube"]
tiles, tj = "", ""
for i, n in enumerate(APPS):
    x, y = 130 + (i % 2) * 430, 822 + (i // 2) * 294; t = L("baru", T(n.lower(), 10))
    tiles += (f'<div class="glass" id="br-a{i}" style="left:{x}px;top:{y}px;width:390px;height:270px"><div style="position:absolute;left:110px;top:28px">{app_icon(n, 150)}</div>'
              f'<div class="nm">{n}</div><div class="lk" id="br-l{i}">{ic(LOCK, 74)}</div></div>')
    tj += f'tl.fromTo("#br-a{i}",{{opacity:0,y:60}},{{opacity:1,y:0,duration:.3,ease:"power3.out"}},{L("baru", T("buka akaun")) + i*.08:.3f});' + pop(f"#br-l{i}", t, 2) + to(f"#br-a{i}", 'borderColor:"rgba(229,72,77,.9)",duration:.15', t)
S["baru"] = dict(css=r"""
#root .glass .nm { position:absolute; left:0; right:0; top:202px; text-align:center; font:900 36px "Inter"; line-height:1; color:#eef0ff; }
#root .lk { position:absolute; left:240px; top:110px; width:96px; height:96px; border-radius:50%; background:#e5484d; box-shadow:0 0 40px rgba(229,72,77,.7); } #root .lk svg { position:absolute; left:11px; top:9px; }
#br-d { top:396px; font-size:176px; letter-spacing:-9px; text-shadow:0 0 100px rgba(91,140,255,.6); }
#br-w { top:606px; } #br-t { top:612px; font-size:66px; letter-spacing:-2px; }
""", html=f"""
<div class="kick">AKAUN BAHARU</div>
<div class="c big" id="br-d">1.1.2027</div>
<div class="c" id="br-w"><span class="pill pr" style="font-size:44px;padding:26px 54px">BAWAH 16 TAHUN</span></div>
<div class="c big" id="br-t">TAK BOLEH DAFTAR</div>{tiles}
""", js=slam("#br-d", L("baru", T("1 januari")), 1.7) + pop("#br-w", L("baru", T("budak bawah")), 1.5)
    + to("#br-w", 'y:-14,scale:.9,duration:.2', L("baru", T("tak boleh")) - .05) + pop("#br-t", L("baru", T("tak boleh")), 1.3) + f'tl.set("#br-t",{{y:94}},0);\n' + tj)

# ------------------------------------------------------------------ 03 AKAUN SEDIA ADA
random.seed(4)
avs, aj = "", ""
t_sm, t_mac = L("ada", T("semak berperingkat")), L("ada", T("31 mac"))
R, C = 4, 6; FLAG = {8, 16, 21}                             # a few accounts get flagged, not all
for r in range(R):
    for c in range(C):
        i = r * C + c; x, y = 155 + c * 154, 640 + r * 150
        avs += (f'<g transform="translate({x} {y})"><g id="ad-a{i}"><circle r="56" fill="#141d3d" stroke="#5b6582" stroke-width="4"/><circle cy="-13" r="17" fill="#8a93ad"/><path d="M-32 34 C-32 4 32 4 32 34Z" fill="#8a93ad"/></g>'
                f'<g id="ad-k{i}"><circle cx="40" cy="38" r="21" fill="{RED if i in FLAG else BLUE}" stroke="#fff" stroke-width="4"/><path d="{"M40 27 V40 M40 48 V49" if i in FLAG else "M31 39 L38 46 L50 31"}" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></g></g>')
        t = t_sm + (c + r * .12) / C * (t_mac + .35 - t_sm)
        aj += f'tl.set("#ad-k{i}",{{opacity:0}},0);tl.fromTo("#ad-k{i}",{{opacity:0,scale:2,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,duration:.18}},{t:.3f});tl.fromTo("#ad-a{i}",{{opacity:0}},{{opacity:.95,duration:.2}},{.1 + (r + c) * .04:.3f});\n'
S["ada"] = dict(css=r"""
#ad-h { top:400px; font-size:92px; letter-spacing:-4px; } #ad-n { top:396px; font-size:84px; letter-spacing:-3px; } #ad-s { position:absolute; left:0; top:0; }
#ad-sc { position:absolute; left:80px; top:566px; width:12px; height:610px; border-radius:6px; background:#fff; box-shadow:0 0 50px 14px rgba(91,140,255,.8); }
#ad-ln { position:absolute; left:120px; top:1262px; width:840px; height:14px; border-radius:7px; background:#1d2948; } #ad-lf { position:absolute; left:120px; top:1262px; width:840px; height:14px; border-radius:7px; background:#2f6bff; }
#root .dt { position:absolute; top:1302px; font:900 46px "Inter"; line-height:1; } #ad-d1 { left:120px; } #ad-d2 { right:120px; color:#5b8cff; }
""", html=f"""
<div class="kick">AKAUN SEDIA ADA</div>
<div class="c big" id="ad-h">YANG DAH ADA?</div><div class="c big" id="ad-n"><span style="color:{BLUE2}">BUKAN</span> SEMUA TUTUP</div>
<svg id="ad-s" width="1080" height="1240" viewBox="0 0 1080 1240" data-layout-ignore>{avs}</svg><div id="ad-sc" data-layout-ignore></div>
<div id="ad-ln"></div><div id="ad-lf"></div><div class="dt" id="ad-d1">1 JAN</div><div class="dt" id="ad-d2">31 MAC</div>
""", js=aj + to("#ad-h", 'opacity:0,y:-40,duration:.15', L("ada", T("bukan semua")) - .12) + pop("#ad-n", L("ada", T("bukan semua")), 1.4)
    + rise("#ad-ln", L("ada", T("hari tu")) - .1, 20, .25) + pop("#ad-d1", L("ada", T("hari tu")), 1.5)
    + hide("#ad-sc") + to("#ad-sc", 'opacity:1,duration:.1', t_sm - .1) + fromto("#ad-sc", "x:0", f'x:910,duration:{t_mac + .45 - t_sm:.2f},ease:"none"', t_sm - .05)
    + f'tl.to("#ad-sc",{{opacity:0,duration:.15}},{t_mac + .45:.3f});\n' + fromto("#ad-lf", 'scaleX:0,transformOrigin:"0% 50%"', f'scaleX:1,duration:{t_mac + .3 - t_sm:.2f},ease:"none"', t_sm) + pop("#ad-d2", t_mac, 1.8))

# ------------------------------------------------------------------ 04 DIMINTA / TAK DIMINTA
S["minta"] = dict(css=r"""
#root .cd { left:90px; width:900px; height:410px; } #root .cd .h { position:absolute; left:56px; top:56px; font:900 34px "Inter"; line-height:1; letter-spacing:5px; color:#8a93ad; }
#root .cd .b { position:absolute; left:52px; top:128px; font:900 88px "Inter"; line-height:1.08; letter-spacing:-3.5px; }
#root .rd { position:absolute; right:52px; top:150px; width:150px; height:150px; border-radius:50%; } #root .rd svg { position:absolute; left:15px; top:15px; }
#mt-a { top:420px; } #mt-b { top:880px; }
#mt-ar { background:#2f6bff; box-shadow:0 0 70px rgba(47,107,255,.7); } #mt-br { background:#fff; } #mt-br i { position:absolute; left:40px; top:66px; width:70px; height:18px; border-radius:9px; background:#0a0f1f; }
""", html=f"""
<div class="kick">KENA BUAT APA?</div>
<div class="glass cd" id="mt-a"><div class="h">KALAU PLATFORM MINTA</div><div class="b" id="mt-at">Sahkan<br>umur kau</div><div class="rd" id="mt-ar">{ic(CHECK, 120)}</div></div>
<div class="glass cd" id="mt-b"><div class="h">KALAU TAK DIMINTA</div><div class="b" id="mt-bt">Tak payah<br>buat apa-apa</div><div class="rd" id="mt-br"><i></i></div></div>
""", js=rise("#mt-a", .06, 60, .35) + pop("#mt-at", L("minta", T("sahkan umur", 20)), 1.2) + pop("#mt-ar", L("minta", T("baru kau")), 1.8)
    + to("#mt-a", f'borderColor:"{BLUE2}",duration:.2', L("minta", T("baru kau")))
    + rise("#mt-b", L("minta", T("kalau tak")) - .05, 60, .3) + to("#mt-a", 'opacity:.45,duration:.25', L("minta", T("kalau tak"))) + pop("#mt-bt", L("minta", T("tak payah")), 1.2) + pop("#mt-br", L("minta", T("apaapa")), 1.8))

# ------------------------------------------------------------------ 05 MESEJ PALSU
t_msg, t_jk, t_ic, t_app = (L("palsu", t) for t in (T("mesej"), T("jangan klik"), T("jangan hantar"), T("buka app")))
S["palsu"] = dict(css=r"""
#ps-m { left:90px; top:430px; width:900px; height:420px; background:#eef0ff; border-color:#eef0ff; color:#0a0f1f; }
#ps-av { position:absolute; left:48px; top:46px; width:96px; height:96px; border-radius:50%; background:#5b6582; color:#fff; text-align:center; font:900 60px "Inter"; line-height:96px; }
#ps-n { position:absolute; left:172px; top:58px; font:900 38px "Inter"; line-height:1; } #ps-s { position:absolute; left:172px; top:106px; font:700 28px "Inter"; line-height:1; color:#5b6582; }
#ps-1 { position:absolute; left:48px; top:190px; font:900 66px "Inter"; line-height:1; letter-spacing:-2px; }
#ps-2 { position:absolute; left:48px; top:288px; height:92px; padding:0 40px; border-radius:46px; background:#2f6bff; color:#fff; font:900 42px "Inter"; line-height:92px; }
#ps-st { position:absolute; left:0; right:0; top:560px; text-align:center; } #ps-st span { display:inline-block; font:900 110px "Inter"; line-height:1; letter-spacing:-2px; color:#fff; background:#e5484d; border-radius:36px; padding:34px 50px; box-shadow:0 20px 90px rgba(229,72,77,.7); white-space:nowrap; }
#ps-ic { left:270px; top:910px; width:540px; height:330px; background:linear-gradient(135deg,#1c3277,#0f1a3a); border-color:#5b8cff; }
#ps-ic b { position:absolute; left:40px; top:36px; font:900 32px "Inter"; line-height:1; letter-spacing:3px; } #ps-ic u { position:absolute; display:block; height:20px; border-radius:10px; background:rgba(255,255,255,.35); }
#ps-ix { position:absolute; left:640px; top:1090px; width:190px; height:190px; border-radius:50%; background:#e5484d; box-shadow:0 0 70px rgba(229,72,77,.8); } #ps-ix svg { position:absolute; left:15px; top:15px; }
#ps-ap { position:absolute; left:360px; top:500px; width:360px; height:360px; } #ps-rg { position:absolute; left:320px; top:460px; width:440px; height:440px; border-radius:110px; border:8px solid #5b8cff; }
#ps-t { top:960px; font-size:104px; letter-spacing:-4px; } #ps-c { top:1110px; } #ps-no { top:1296px; }
""", html=f"""
<div class="kick" id="ps-k">HATI-HATI</div>
<div class="glass" id="ps-m"><div id="ps-av">?</div><div id="ps-n">Nombor tak dikenali</div><div id="ps-s">sekarang</div><div id="ps-1">Sahkan umur anda</div><div id="ps-2">KLIK SINI ›</div></div>
<div id="ps-st"><span>JANGAN KLIK</span></div>
<div class="glass" id="ps-ic"><b>GAMBAR IC</b><svg style="position:absolute;left:40px;top:100px" width="150" height="180" viewBox="0 0 150 180"><rect width="150" height="180" rx="18" fill="#2a448f"/><circle cx="75" cy="70" r="32" fill="#c9d6ff"/><path d="M18 180 C18 108 132 108 132 180Z" fill="#c9d6ff"/></svg>
<u style="left:226px;top:112px;width:250px"></u><u style="left:226px;top:158px;width:200px"></u><u style="left:226px;top:204px;width:230px"></u><u style="left:226px;top:250px;width:130px"></u></div>
<div id="ps-ix">{ic(CROSS, 160)}</div>
<div class="note" id="ps-no">*contoh mesej, ilustrasi</div>
<div id="ps-rg" data-layout-ignore></div><div id="ps-ap">{app_icon("TikTok", 360)}</div>
<div class="c big" id="ps-t">BUKA APP SENDIRI</div><div class="c" id="ps-c"><span class="pill pb" style="font-size:44px;padding:26px 54px">SEMAK KAT SITU</span></div>
""", js=hide("#ps-m") + fromto("#ps-m", "opacity:0,y:-160", 'opacity:1,y:0,duration:.4,ease:"back.out(1.5)"', t_msg - .1) + rise("#ps-no", t_msg + .2, 10, .2)
    + pop("#ps-1", L("palsu", T("sahkan umur", 27)), 1.2) + pop("#ps-2", L("palsu", T("klik sini")), 1.4)
    + hide("#ps-st") + fromto("#ps-st", "opacity:0,scale:2.4,rotation:-12", 'opacity:1,scale:1,rotation:-6,duration:.2,ease:"power4.in"', t_jk - .08)
    + to("#ps-m", 'x:8,duration:.05,yoyo:true,repeat:5', t_jk + .1)
    + rise("#ps-ic", t_ic - .05, 120, .35) + slam("#ps-ix", L("palsu", T("gambar ic")) + .1, 2.2)
    + "".join(to(q, 'opacity:0,duration:.14', t_app - .14) for q in ("#ps-m", "#ps-st", "#ps-ic", "#ps-ix", "#ps-no"))
    + pop("#ps-ap", t_app + .03, .4, .4) + pop("#ps-t", L("palsu", T("app tu")), 1.3) + hide("#ps-rg") + fromto("#ps-rg", "opacity:1,scale:.8", 'opacity:0,scale:1.5,duration:.9', L("palsu", T("sendiri")))
    + pop("#ps-c", L("palsu", T("semak kat")), 1.5))

# ------------------------------------------------------------------ 06 ANAK (memories burst out of one app)
def ph_svg(inner, bg="#1a2f6e"): return f'<svg width="246" height="206" viewBox="0 0 246 206" style="display:block"><rect width="246" height="206" fill="{bg}"/>{inner}</svg>'
def mini(x, s, c="#eef0ff"): return f'<g transform="translate({x} 206) scale({s})" fill="{c}"><circle cy="-88" r="21"/><path d="M-34 0 C-36 -44 -26 -62 0 -62 C26 -62 36 -44 34 0Z"/></g>'
PICS = [ph_svg(mini(85, 1.25) + mini(163, 1.1, "#8fb0ff"), "#2347a8"), ph_svg(mini(52, 1, "#8fb0ff") + mini(123, 1.3) + mini(194, 1, "#8fb0ff"), "#16224a"),
  ph_svg(mini(75, 1.1) + mini(171, 1.1) + '<path d="M95 128 L123 76 L151 128" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>', "#2f6bff"),
  ph_svg('<circle cx="123" cy="118" r="44" fill="#eef0ff"/><path d="M0 206 V150 C50 110 90 150 130 140 C180 126 210 150 246 132 V206Z" fill="#0c1838"/>', "#3a63d8"),
  ph_svg('<path d="M66 82 L78 38 L104 64 H142 L168 38 L180 82 C196 166 50 166 66 82Z" fill="#eef0ff"/><circle cx="100" cy="98" r="8" fill="#0a1230"/><circle cx="146" cy="98" r="8" fill="#0a1230"/><path d="M116 116 H130 L123 125Z" fill="#0a1230"/>', "#1d2f66"),
  ph_svg('<g fill="none" stroke="#eef0ff" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"><circle cx="72" cy="134" r="34"/><circle cx="176" cy="134" r="34"/><path d="M72 134 L104 82 H152 L176 134 M104 82 L124 134 H72 M124 134 L152 82 L146 60 H166 M94 72 H114"/></g>', "#2347a8"),
  ph_svg('<rect x="58" y="106" width="130" height="64" rx="12" fill="#eef0ff"/><path d="M58 126 C76 144 92 118 108 132 C126 146 146 118 164 132 C176 140 188 128 188 126 V106 H58Z" fill="#8fb0ff"/><g stroke="#fff" stroke-width="8" stroke-linecap="round"><path d="M92 102 V76 M123 102 V70 M154 102 V76"/></g><g fill="#fff"><circle cx="92" cy="60" r="7"/><circle cx="123" cy="54" r="7"/><circle cx="154" cy="60" r="7"/></g>', "#16224a"),
  ph_svg('<circle cx="123" cy="104" r="58" fill="#eef0ff"/><path d="M123 76 L150 96 L140 128 H106 L96 96Z" fill="#0a1230"/><path d="M123 76 V46 M150 96 L179 88 M140 128 L157 152 M106 128 L89 152 M96 96 L67 88" stroke="#0a1230" stroke-width="7"/>', "#2f6bff"),
  ph_svg(mini(80, 1.35, "#8fb0ff") + mini(168, .95) + '<path d="M123 54 C107 28 72 42 86 68 C94 84 112 94 123 104 C134 94 152 84 160 68 C174 42 139 28 123 54Z" transform="translate(41 2) scale(.66)" fill="#fff"/>', "#1a2f6e")]
random.seed(3); ROT = [random.uniform(-5, 5) for _ in PICS]
def pol(p, i, x, y, s=1): return f'<div class="pol" id="{p}{i}" style="left:{x}px;top:{y}px">{PICS[i]}</div>'
PXY = [(105 + c * 298, 420 + r * 305) for r in range(3) for c in range(3)]
POLCSS = '#root .pol { position:absolute; width:274px; height:276px; padding:14px; border-radius:14px; background:#eef0ff; box-shadow:0 18px 50px rgba(0,0,0,.55); }\n'
pj = ""
for i, (x, y) in enumerate(PXY):
    t = L("anak", (T("kawan"), T("gambar dia"), T("kenangan"))[i // 3]) + (i % 3) * .13 - .04
    pj += hide(f"#an-p{i}") + fromto(f"#an-p{i}", f"opacity:0,x:{403 - x},y:{742 - y},scale:.3,rotation:0", f'opacity:1,x:0,y:0,scale:1,rotation:{ROT[i]:.1f},duration:.42,ease:"back.out(1.3)"', t)
t_sa = L("anak", T("satu app"))
S["anak"] = dict(css=POLCSS + r"""
#an-m { top:690px; font-size:150px; letter-spacing:-7px; text-shadow:0 0 110px rgba(140,175,255,.8); } #an-s { top:610px; font-size:52px; color:#8a93ad; letter-spacing:-1px; }
#an-ap { position:absolute; left:400px; top:700px; width:280px; height:280px; } #an-1 { top:1040px; font-size:72px; letter-spacing:-2px; }
#an-gl { position:absolute; left:-60px; top:380px; width:1200px; height:1040px; background:radial-gradient(ellipse 50% 50% at 50% 50%,rgba(150,180,255,.5),transparent 72%); }
""", html=f"""
<div id="an-gl" data-layout-ignore></div><div class="kick">UNTUK MAK AYAH</div>
<div class="c big" id="an-s">Dan ini, untuk</div><div class="c big" id="an-m">MAK AYAH</div>
<div id="an-ap">{app_icon("TikTok", 280)}</div><div class="c big" id="an-1">cuma satu app</div>
{"".join(pol("an-p", i, x, y) for i, (x, y) in enumerate(PXY))}
""", js=pop("#an-m", L("anak", T("mak ayah")), 1.25, .4) + to("#an-m", 'opacity:0,duration:.18', L("anak", T("bagi kita")) + .3) + to("#an-s", 'opacity:0,duration:.18', L("anak", T("bagi kita")) + .3)
    + pop("#an-ap", L("anak", T("cuma")) - .1, .5, .4) + rise("#an-1", t_sa, 24, .3) + to("#an-1", 'opacity:0,duration:.16', L("anak", T("bagi anak")) + .2)
    + to("#an-ap", 'scale:1.18,duration:.5,yoyo:true,repeat:1,ease:"sine.inOut"', L("anak", T("bagi anak"))) + hide("#an-gl") + fromto("#an-gl", "opacity:0", "opacity:1,duration:1.6", L("anak", T("bagi anak"))) + pj)

# ------------------------------------------------------------------ 07 HILANG (same grid goes dark, last one standing)
hj = ""; order = [2, 6, 0, 7, 3, 5, 1, 4, 8]
for k, i in enumerate(order):
    t = .22 + k * .105
    hj += f'tl.set("#hl-p{i}",{{rotation:{ROT[i]:.1f}}},0);tl.to("#hl-p{i}",{{opacity:{0 if i != 8 else .0},scale:.7,y:60,duration:.22,ease:"power2.in"}},{t:.3f});\n'
S["hilang"] = dict(css=POLCSS + r"""
#hl-t { top:760px; font-size:150px; letter-spacing:-6px; color:#e5484d; text-shadow:0 0 100px rgba(229,72,77,.6); } 
#root .em { position:absolute; width:274px; height:276px; border-radius:14px; border:4px dashed rgba(138,147,173,.35); }
""", html=f"""
<div class="kick">JANGAN TUNGGU</div>
{"".join(f'<div class="em" style="left:{x}px;top:{y}px" data-layout-ignore></div>' for x, y in PXY)}
{"".join(pol("hl-p", i, x, y) for i, (x, y) in enumerate(PXY))}<div class="c big" id="hl-t">HILANG</div>
""", js=hj + slam("#hl-t", L("hilang", T("hilang")) - .04, 1.6))

# ------------------------------------------------------------------ 08 CAKAP (parent + child, backlit)
GLOW = "position:absolute;left:-60px;top:480px;width:1200px;height:940px;background:radial-gradient(ellipse 48% 52% at 50% 50%,rgba(214,226,255,.62),rgba(91,140,255,.3) 38%,transparent 74%)"
FADE = "position:absolute;left:0;top:0;-webkit-mask-image:linear-gradient(#000 1220px,transparent 1410px);mask-image:linear-gradient(#000 1220px,transparent 1410px)"
S["cakap"] = dict(css=r"""
#ck-1 { top:392px; font-size:128px; letter-spacing:-5px; } #ck-2 { top:392px; font-size:128px; letter-spacing:-5px; text-shadow:0 0 90px rgba(140,175,255,.9); }
""", html=f"""
<div class="kick">MAK AYAH + ANAK</div><div style="{GLOW}" data-layout-ignore></div>
<svg style="{FADE}" width="1080" height="1420" viewBox="0 0 1080 1420" data-layout-ignore><g id="ck-a">{person("ck-p", 400, 1440, 1.85, "girl", "#0a1230", "#8fb0ff")}</g><g id="ck-b">{kid("ck-k", 690, 1440, 1.95, "#060a1a")}</g></svg>
<div class="c big" id="ck-1">BERCAKAP</div><div class="c big" id="ck-2">MALAM NI.</div>
""", js=pop("#ck-1", L("cakap", T("bercakap")), 1.2) + to("#ck-1", 'opacity:0,duration:.1', L("cakap", T("cakap malam")) - .05) + pop("#ck-2", L("cakap", T("malam ni")) - .08, 1.4)
    + fromto("#ck-a", "x:-90", 'x:0,duration:1,ease:"power2.out"', 0) + fromto("#ck-b", "x:90", 'x:0,duration:1,ease:"power2.out"', 0)
    + to("#ck-p-h", 'x:9,duration:.4,ease:"sine.inOut"', L("cakap", T("bercakap"))) + to("#ck-k-h", 'x:-7,y:-3,rotation:-4,svgOrigin:"0 -212",duration:.4,ease:"sine.inOut"', L("cakap", T("bercakap"))))

# ------------------------------------------------------------------ 09 SIMPAN (photos drop into a folder)
sj, sp = "", ""
for k, i in enumerate((8, 3, 6)):
    x = 105 + k * 298; t = L("simpan", (T("gambar dan"), T("video dia"), T("dulu"))[k]) - .02
    sp += pol("sp-p", i, x, 430); sj += f'tl.set("#sp-p{i}",{{rotation:{ROT[i]:.1f}}},0);tl.to("#sp-p{i}",{{x:{403 - x},y:400,scale:.55,rotation:0,duration:.36,ease:"power2.in"}},{t:.3f});tl.to("#sp-p{i}",{{opacity:0,duration:.05}},{t + .34:.3f});tl.to("#sp-f",{{scale:1.06,duration:.08,yoyo:true,repeat:1}},{t + .34:.3f});\n'
S["simpan"] = dict(css=POLCSS + r"""
#sp-f { position:absolute; left:270px; top:810px; width:540px; height:400px; } #sp-t { position:absolute; left:0; right:0; top:1010px; text-align:center; font:900 84px "Inter"; line-height:1; letter-spacing:-2px; color:#fff; } #sp-n { top:1270px; }
""", html=f"""
<div class="kick">BUAT SEKARANG</div>
<svg style="position:absolute;left:270px;top:810px" width="540" height="400" viewBox="0 0 540 400" data-layout-ignore><path d="M10 60 C10 30 30 14 56 14 H190 L240 64 H484 C512 64 530 82 530 110 V340 H10Z" fill="#1c3277"/></svg>{sp}
<div id="sp-f"><svg width="540" height="400" viewBox="0 0 540 400"><path d="M10 130 H530 V350 C530 376 512 392 486 392 H54 C28 392 10 376 10 350Z" fill="#2f6bff"/></svg></div><div id="sp-t">SIMPAN</div>
<div class="c" id="sp-n"><span class="pill pw" style="font-size:36px">GAMBAR + VIDEO DIA</span></div>
""", js=sj + pop("#sp-t", L("simpan", T("simpan")) + .02, 1.3) + pop("#sp-n", L("simpan", T("gambar dan")), 1.3))

# ------------------------------------------------------------------ 10 KITA
S["kita"] = dict(css=r"""
#kt-r { position:absolute; left:290px; top:470px; width:500px; height:500px; border-radius:50%; border:22px solid #e5484d; box-shadow:0 0 110px rgba(229,72,77,.5); text-align:center; font:900 230px "Inter"; line-height:440px; letter-spacing:-12px; text-indent:-12px; }
#kt-a { top:1060px; font-size:84px; letter-spacing:-3px; } #kt-2 { position:absolute; inset:0; } #kt-t { top:392px; font-size:146px; letter-spacing:-6px; text-shadow:0 0 110px rgba(140,175,255,.95); } #kt-j { top:410px; font-size:88px; letter-spacing:-3px; }
""", html=f"""
<div id="kt-1"><div id="kt-r">16</div><div class="c big" id="kt-a">TUTUP AKAUN</div></div>
<div id="kt-2"><div style="{GLOW}" id="kt-g" data-layout-ignore></div>
<svg style="{FADE}" width="1080" height="1420" viewBox="0 0 1080 1420" data-layout-ignore>{person("kt-m", 300, 1440, 1.85, "girl", "#0a1230", "#8fb0ff")}{person("kt-f", 790, 1440, 1.98, "man", "#0a1230", "#8fb0ff")}{kid("kt-k", 545, 1440, 1.62, "#060a1a")}</svg>
<div class="c big" id="kt-j">YANG JAGA ANAK</div><div class="c big" id="kt-t">TETAP KITA</div></div>
<div class="kick" id="kt-k0">HAD UMUR</div>
""", js=pop("#kt-r", L("kita", T("had umur")), 1.4) + pop("#kt-a", L("kita", T("tutup akaun")), 1.4) + to("#kt-1", 'opacity:0,duration:.18', L("kita", T("tapi yang")) - .16) + to("#kt-k0", 'opacity:0,duration:.18', L("kita", T("tapi yang")) - .16)
    + hide("#kt-2") + to("#kt-2", 'opacity:1,duration:.4', L("kita", T("tapi yang")) - .02) + rise("#kt-j", L("kita", T("tapi yang")) + .08, 30, .25) + to("#kt-j", 'opacity:0,duration:.12', L("kita", T("tetap")) - .1) + pop("#kt-t", L("kita", T("tetap")), 1.25, .4)
    + fromto("#kt-g", "scale:.9", 'scale:1.12,duration:2', L("kita", T("tapi yang"))))

# ------------------------------------------------------------------ 11 AKHIR
t_se, t_ta = L("akhir", T("setuju")), L("akhir", T("ke tak"))
S["akhir"] = dict(css=r"""
#ak-1 { top:400px; font-size:128px; letter-spacing:-5px; } #ak-2 { top:548px; font-size:76px; letter-spacing:-3px; }
#root .vt { position:absolute; top:730px; width:430px; height:400px; border-radius:44px; } #root .vt b { position:absolute; left:0; right:0; top:268px; text-align:center; font:900 56px "Inter"; line-height:1; letter-spacing:-1px; } #root .vt .o { position:absolute; left:135px; top:62px; width:160px; height:160px; border-radius:50%; background:rgba(255,255,255,.18); } #root .vt svg { position:absolute; left:15px; top:15px; }
#ak-a { left:90px; background:#2f6bff; box-shadow:0 0 80px rgba(47,107,255,.5); } #ak-b { left:560px; background:#e5484d; box-shadow:0 0 80px rgba(229,72,77,.45); }
#ak-k { top:1210px; } #ak-s { top:1346px; font-size:44px; letter-spacing:-.5px; }
""", html=f"""
<div class="kick">KAU PULA?</div>
<div class="c big" id="ak-1">BAWAH 16</div><div class="c big" id="ak-2">TAK BOLEH ADA TIKTOK</div>
<div class="vt" id="ak-a"><div class="o">{ic(CHECK, 130)}</div><b>SETUJU</b></div><div class="vt" id="ak-b"><div class="o">{ic(CROSS, 130)}</div><b>TAK SETUJU</b></div>
<div class="c" id="ak-k"><span class="pill pw" style="font-size:44px;padding:26px 54px">KOMEN ↓</span></div>
<div class="c big" id="ak-s">Share kat mak ayah yang patut tahu</div>
""", js=pop("#ak-1", L("akhir", T("bawah 16", 50)), 1.4) + pop("#ak-2", L("akhir", T("tak boleh", 50)), 1.3) + pop("#ak-a", t_se, 1.5) + pop("#ak-b", t_ta, 1.5)
    + pop("#ak-k", L("akhir", VO_LEN) + .2, 1.6) + rise("#ak-s", L("akhir", VO_LEN) + .3, 30, .3) + to("#ak-k", 'scale:1.08,duration:.3,yoyo:true,repeat:3,ease:"sine.inOut"', L("akhir", VO_LEN) + .8))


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
KEY_RED = {"ditutup.", "hilang,", "IC.", "tutup"}
KEY_BLUE = {"TikTok", "TikTok,", "Facebook,", "Instagram,", "YouTube.", "Mac.", "Januari,", "sendiri,", "Simpan", "kita.", "setuju", "Kenangan"}
def color(w):
    t = w["text"]
    if t == "tutup" and w["start"] < 30: return None
    if t == "TikTok." : return BLUE2
    return RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("bawah", "16"), ("bawah", "16,"), ("16", "tahun"), ("tak", "boleh"), ("31", "Mac."), ("1", "Januari,"), ("mak", "ayah."), ("umur", "kau."), ("akaun", "baru."), ("gambar", "IC."), ("hari", "tu.")}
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
OVERRIDE = {}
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
RED_ON = [(t_16, .8), (ST["baru"], .3), (T("tiktok facebook"), .7), (ST["ada"], 0), (T("jangan klik"), .9), (T("buka app"), 0), (ST["hilang"], .8), (ST["cakap"], 0), (T("tutup akaun"), .5), (T("tapi yang"), 0), (T("setuju"), .4)]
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
  <div class="clk" id="clk-a"><i></i>MULA 1 JAN</div>
  <div class="clk" id="clk-b"><i></i>HINGGA 31 MAC</div>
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
tl.to("#clk-a",{{opacity:0,duration:.1}},{T("31 mac") - .1:.2f});
tl.fromTo("#clk-b",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{T("31 mac") - .05:.2f});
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

# ------------------------------------------------------------------ COVER (boards/cover.html -> cover.jpg)
COVER = f"""<!doctype html><html><head><meta charset="utf-8"><style>
* {{ margin:0; padding:0; box-sizing:border-box; }} body {{ width:1080px; height:1920px; overflow:hidden; background:radial-gradient(ellipse 120% 60% at 50% 0%,#132250 0,#070a14 55%,#030407 100%); }}
{BASE_CSS}{WHEEL_CSS} #root {{ width:1080px; height:1920px; }}
</style></head><body><div id="root">
<div style="position:absolute;left:-100px;top:900px;width:1280px;height:1000px;background:radial-gradient(ellipse 50% 50% at 50% 50%,rgba(229,72,77,.38),transparent 70%)"></div>
<div style="position:absolute;inset:0;transform:translateY(-215px) scale(.98)">{phone("cv", 390, NUMS)}</div>
<div style="position:absolute;left:0;top:1010px;width:1080px;height:910px;background:linear-gradient(transparent,#04060c 24%,rgba(4,6,12,.6))"></div>
<div class="c" style="top:1052px"><span class="pill pb" style="font-size:40px;padding:24px 44px">SEMAKAN MULA 1 JANUARI</span></div>
<div class="c big" style="top:1172px;font-size:150px;letter-spacing:-7px;text-shadow:0 8px 50px rgba(0,0,0,.8)">BAWAH 16?</div>
<div class="c" style="top:1346px"><span class="pill pr" style="font-size:78px;letter-spacing:-2.5px;padding:34px 46px;border-radius:70px">AKAUN BOLEH DITUTUP</span></div>
<div class="c big" style="top:1538px;font-size:32px;letter-spacing:6px;color:#a9b3cc">TIKTOK · FACEBOOK · INSTAGRAM · YOUTUBE</div>
</div><style>#cv-col {{ transform:translateY({ypos(15)}px); }} #cv-hl {{ background:#e5484d !important; }} #cv-col .n {{ color:#a9b3cc; }} #cv-col #cv-n15 {{ color:#fff; }}</style></body></html>"""
open(os.path.join(ROOT, "boards", "cover.html"), "w").write(COVER)
