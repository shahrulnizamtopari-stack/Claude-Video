#!/usr/bin/env python3
"""Build index.html + compositions/*.html for spm-menteri-video ("Doakan Saya"), MERAH BIRU look.
Builder pattern from umno-16hari-video/tools/build.py. Beat times come from the transcript with T("phrase").
"""
import json, os, random, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                               os.path.join(ROOT, "assets", "voiceover.mp3")], capture_output=True, text=True).stdout)
TOTAL = round(VO_LEN + 2.4, 2)

# ------------------------------------------------------------------ transcript + word lookup
words = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
words = words.get("words", words) if isinstance(words, dict) else words
RAW = [dict(text=w["text"].strip(), start=w["start"], end=w["end"]) for w in words if w["text"].strip()]
FIX = {"studio": "Studio", "desakkan": "desakan", "Fadlina": "Fadhlina", "Sidak": "Sidek", "topereksaan": "peperiksaan", "Dewan": "dewan", "Semula": "semula"}
for w in RAW:
    for a, b in FIX.items(): w["text"] = w["text"].replace(a, b)
k = next(i for i, w in enumerate(RAW) if w["text"] == "Kak"); RAW[k] = dict(text="Kaabah.", start=RAW[k]["start"], end=RAW[k + 1]["end"]); del RAW[k + 1]
RAW[-1]["text"] = "jawatan?"
def fix_at(phrase, k, text):                               # punctuation: words phrase[0..], change word k
    ps = phrase.split()
    for i in range(len(RAW)):
        if [w["text"] for w in RAW[i:i + len(ps)]] == ps: RAW[i + k]["text"] = text; return
    raise SystemExit("fix_at: " + phrase)
fix_at("pergi sajalah", 1, "sajalah."); fix_at("sajalah. doakan", 1, "Doakan"); fix_at("bocorkan soalan,", 1, "soalan."); fix_at("soalan. tapi", 1, "Tapi")
fix_at("dia seorang, lebih", 1, "seorang."); fix_at("seorang. lebih", 1, "Lebih"); fix_at("juga mengaku", 1, "mengaku."); fix_at("Di Malaysia,", 1, "Malaysia?"); fix_at("Malaysia? budak-budak", 1, "Budak-budak")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
TOK = [norm(w["text"]) for w in RAW]
def T(phrase, after=0.0, end=False):
    ps = [norm(p) for p in phrase.split()]
    for i in range(len(TOK) - len(ps) + 1):
        if RAW[i]["start"] + 1e-6 < after: continue
        if all(TOK[i + k].startswith(p) for k, p in enumerate(ps)):
            return RAW[i + len(ps) - 1]["end"] if end else RAW[i]["start"]
    raise SystemExit(f"phrase not found: {phrase!r} after {after}")

IDS = ["doa", "anak", "temb", "balik", "ramai", "podcast", "pilih", "maaf", "cctv", "luar", "malaysia", "akhir"]
CUTS = [0.0] + [T(p, a) - 0.1 for p, a in [("itu kata", 0), ("sebab tarikh", 0), ("dia tak bocorkan", 0), ("dan bukan", 0), ("lepas tu", 0), ("jawab fadhlina", 0), ("ya dia", 0),
        ("tapi dia juga", 0), ("di india", 0), ("di malaysia", 0), ("jadi jawab", 0)]] + [TOTAL]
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
# ------------------------------------------------------------------ 01 DOA (frame 0 = thumbnail)
KAABAH = ('<g id="{p}-k"><path d="M-150 -250 L30 -285 L30 40 L-150 10Z" fill="#05070f" stroke="#8fb0ff" stroke-width="4" stroke-linejoin="round"/><path d="M30 -285 L150 -240 L150 8 L30 40Z" fill="#0a1024" stroke="#8fb0ff" stroke-width="4" stroke-linejoin="round"/>'
          '<path d="M-150 -188 L30 -217 L30 -183 L-150 -158Z M30 -217 L150 -180 L150 -150 L30 -183Z" fill="#dfe8ff" opacity=".85"/></g>')
random.seed(9)
crowd_dots = "".join(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{4 + (y - 1190) / 22:.1f}" ry="{6 + (y - 1190) / 16:.1f}" fill="{random.choice(["#dfe8ff", "#8fb0ff", "#5b8cff"])}" opacity="{random.uniform(.25, .75):.2f}"/>'
                     for x, y in sorted(((random.uniform(20, 1060), 1195 + 190 * random.random() ** 1.2) for _ in range(230)), key=lambda p: p[1]))
S["doa"] = dict(css=r"""
#root .dq { font-size:104px; letter-spacing:-4px; }
#do-1 { top:400px; } #do-2 { top:512px; } #do-3 { top:665px; font-size:122px; letter-spacing:-5px; text-shadow:0 0 90px rgba(140,175,255,.95); }
#do-svg { position:absolute; left:0; top:0; -webkit-mask-image:linear-gradient(#000 1290px,transparent 1400px); mask-image:linear-gradient(#000 1290px,transparent 1400px); }
#do-gl { position:absolute; left:90px; top:760px; width:900px; height:660px; background:radial-gradient(ellipse 50% 50% at 50% 50%,rgba(170,195,255,.6),rgba(91,140,255,.25) 45%,transparent 72%); }
""", html=f"""
<div class="kick">KATA SEORANG CALON SPM</div>
<div id="do-gl" data-layout-ignore></div>
<svg id="do-svg" width="1080" height="1420" viewBox="0 0 1080 1420" data-layout-ignore><g transform="translate(540 1190) scale(.98)">{KAABAH.format(p="do")}</g>{crowd_dots}</svg>
<div class="c big dq" id="do-1">“Mama pergi</div><div class="c big dq" id="do-2">sajalah.</div>
<div class="c big dq" id="do-3">Doakan saya…”</div>
""", js=to("#do-3", 'scale:1.05,duration:.5,yoyo:true,repeat:1,ease:"sine.inOut"', T("doakan")) + 'tl.fromTo("#do-gl",{opacity:.35},{opacity:.6,duration:2.2},0);\n'
    + to("#do-gl", 'opacity:1,duration:.5', T("kaabah") - .1) + 'tl.fromTo("#do-k",{y:26},{y:0,duration:2.8,ease:"power2.out"},0);\n')

# ------------------------------------------------------------------ 02 ANAK + MAK
S["anak"] = dict(css=r"""
#an-gl { position:absolute; left:-60px; top:380px; width:1200px; height:1040px; background:radial-gradient(ellipse 48% 52% at 50% 46%,rgba(214,226,255,.6),rgba(91,140,255,.3) 38%,transparent 74%); }
#an-svg { position:absolute; left:0; top:0; -webkit-mask-image:linear-gradient(#000 1200px,transparent 1400px); mask-image:linear-gradient(#000 1200px,transparent 1400px); }
#an-a { position:absolute; left:140px; width:400px; top:470px; text-align:center; } #an-b { position:absolute; left:540px; width:400px; top:400px; text-align:center; }
""", html=f"""
<div class="kick">SEBUAH KELUARGA</div><div id="an-gl" data-layout-ignore></div>
<svg id="an-svg" width="1080" height="1420" viewBox="0 0 1080 1420" data-layout-ignore><g id="an-ga">{person("an-p1", 350, 1420, 1.75, "boy", "#060a1a", "#8fb0ff")}</g><g id="an-gb">{person("an-p2", 735, 1420, 1.98, "girl", "#0a1230", "#8fb0ff")}</g></svg>
<div id="an-a"><span class="pill pw" style="font-size:36px">CALON SPM</span></div><div id="an-b"><span class="pill pb" style="font-size:36px">MAK DIA</span></div>
""", js=pop("#an-a", L("anak", T("calon spm")), 1.4) + pop("#an-b", L("anak", T("mak dia")), 1.4)
    + f'tl.fromTo("#an-gb",{{x:190,opacity:.15}},{{x:0,opacity:1,duration:.7,ease:"power2.out"}},{L("anak", T("kepada")):.3f});\n'
    + to("#an-p1-h", 'x:7,rotation:4,svgOrigin:"0 -310",duration:.5,ease:"sine.inOut"', L("anak", T("mak dia"))) + to("#an-p2-h", 'x:-7,duration:.5,ease:"sine.inOut"', L("anak", T("mak dia"))))

# ------------------------------------------------------------------ 03 BERTEMBUNG
t_bt = T("bertembung")
S["temb"] = dict(css=r"""
#root .tk { position:absolute; left:110px; width:860px; height:270px; border-radius:36px; }
#root .tk b { position:absolute; left:50px; top:62px; font:900 78px "Inter"; line-height:1; letter-spacing:-2px; } #root .tk i { position:absolute; left:52px; top:164px; font:700 38px "Inter"; font-style:normal; line-height:1; color:rgba(255,255,255,.85); }
#tb-a { top:430px; background:#2f6bff; box-shadow:0 0 70px rgba(47,107,255,.5); } #tb-b { top:745px; background:#e5484d; box-shadow:0 0 70px rgba(229,72,77,.45); }
#tb-x { top:1080px; font-size:104px; letter-spacing:-3px; color:#e5484d; } #tb-n { top:1220px; }
#tb-fl { position:absolute; left:140px; top:500px; width:800px; height:460px; background:radial-gradient(circle,rgba(255,255,255,.9),transparent 65%); }
""", html="""
<div class="kick">JANUARI 2027</div>
<div class="tk" id="tb-a"><b>UMRAH</b><i>perjalanan keluarga</i></div><div class="tk" id="tb-b"><b>ULANG SPM</b><i>tarikh baharu</i></div>
<div id="tb-fl" data-layout-ignore></div><div class="c big" id="tb-x">BERTEMBUNG</div>
<div class="note" id="tb-n">Perkongsian ibu di media sosial,<br>dilapor mStar 3 Dis 2026</div>
""", js=hide("#tb-b") + f'tl.fromTo("#tb-b",{{opacity:0,x:260}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},{L("temb", T("ulang spm")) - .1:.3f});\n'
    + hide("#tb-a") + f'tl.fromTo("#tb-a",{{opacity:0,x:-260}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},.1);\n'
    + to("#tb-a", 'y:52,rotation:-3,duration:.16,ease:"power4.in"', L("temb", t_bt) - .1) + to("#tb-b", 'y:-52,rotation:3,duration:.16,ease:"power4.in"', L("temb", t_bt) - .1)
    + hide("#tb-fl") + f'tl.fromTo("#tb-fl",{{opacity:.9,scale:.6}},{{opacity:0,scale:1.5,duration:.4}},{L("temb", t_bt) + .06:.3f});\n'
    + slam("#tb-x", L("temb", t_bt) + .1, 2) + rise("#tb-n", .5, 20, .3))

# ------------------------------------------------------------------ 04 DUDUK BALIK
lines = "".join(f'<div style="position:absolute;left:70px;top:{250 + i*62}px;width:{w}px;height:18px;border-radius:9px;background:#c9d2ea"></div>' for i, w in enumerate([580, 520, 560, 400, 570, 480, 330]))
t_db = T("duduk")
S["balik"] = dict(css=r"""
#bk-p { position:absolute; left:180px; top:400px; width:720px; height:740px; border-radius:20px; background:#eef0ff; color:#0a0f1f; box-shadow:0 30px 100px rgba(0,0,0,.7); }
#bk-p b { position:absolute; left:70px; top:66px; font:900 60px "Inter"; line-height:1; letter-spacing:-1px; } #bk-p i { position:absolute; left:70px; top:148px; font:700 36px "Inter"; font-style:normal; line-height:1; color:#5b6582; }
#bk-ok { top:1200px; } #bk-ok .pill { font-size:40px; } #bk-no { top:1190px; }
#bk-st { position:absolute; left:0; right:0; top:640px; text-align:center; } #bk-st span { display:inline-block; font:900 190px "Inter"; line-height:1; letter-spacing:2px; color:#e5484d; border:16px solid #e5484d; border-radius:34px; padding:26px 44px; background:rgba(238,240,255,.88); }
""", html=f"""
<div class="kick">SIAPA YANG KENA?</div>
<div id="bk-p"><b>Kertas Soalan</b><i>sudah dijawab</i>{lines}</div>
<div class="c" id="bk-ok"><span class="pill pw">DIA TAK BOCORKAN</span></div>
<div class="c" id="bk-no"><span class="pill pr" style="font-size:50px;padding:26px 52px">DIA YANG KENA</span></div>
<div id="bk-st"><span>ULANG</span></div>
""", js=pop("#bk-ok", L("balik", T("tak bocorkan")), 1.4) + to("#bk-ok", 'opacity:0,duration:.12', L("balik", T("dia yang kena")) - .1) + pop("#bk-no", L("balik", T("dia yang kena")), 1.6)
    + hide("#bk-st") + f'tl.fromTo("#bk-st",{{opacity:0,scale:2.4,rotation:-14}},{{opacity:1,scale:1,rotation:-9,duration:.2,ease:"power4.in"}},{L("balik", t_db) - .08:.3f});\n'
    + to("#bk-p", 'rotation:1.6,duration:.08,yoyo:true,repeat:1', L("balik", t_db) + .12))

# ------------------------------------------------------------------ 05 RAMAI (desks)
def desk(i, x, y, s, op):
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><g id="rm-d{i}" opacity="{op}"><circle cx="0" cy="-34" r="13"/><path d="M-22 -4 C-22 -24 22 -24 22 -4Z"/><rect x="-34" y="-2" width="68" height="10" rx="3"/><path d="M-28 8 V30 M28 8 V30" stroke-width="6" stroke-linecap="round"/></g></g>'
dks, dj, n = "", "", 0
order = sorted([(r, c) for r in range(8) for c in range(12)], key=lambda p: (p[0] - 3) ** 2 * 1.6 + (p[1] - 5.5) ** 2)
t_rm = L("ramai", T("lebih 400")) - .15
for n, (r, c) in enumerate(order):
    dks += desk(n, 60 + c * 87.3, 800 + r * 72, .98, 1)
    t = .05 if n == 0 else t_rm + 1.25 * (n / 95) ** .7
    if n: dj += f'tl.fromTo("#rm-d{n}",{{opacity:0}},{{opacity:1,duration:.1}},{t:.3f});'
S["ramai"] = dict(css=r"""
#rm-n { top:400px; font-size:204px; letter-spacing:-10px; text-shadow:0 0 110px rgba(229,72,77,.5); } #rm-l { top:640px; font-size:80px; letter-spacing:14px; text-indent:14px; } #rm-s { position:absolute; left:0; top:0; }
#rm-1 { top:480px; font-size:120px; letter-spacing:-4px; }
""", html=f"""
<div class="kick">BUKAN DIA SEORANG</div>
<div class="c big" id="rm-n">400,000+</div><div class="c big" id="rm-l">CALON SPM</div><div class="c big" id="rm-1">DIA SEORANG?</div>
<svg id="rm-s" width="1080" height="1420" viewBox="0 0 1080 1420" fill="{BLUE2}" stroke="{BLUE2}" data-layout-ignore>{dks}</svg>
""", js=dj + "\n" + to("#rm-1", 'opacity:0,y:-60,duration:.18', t_rm - .05) + hide("#rm-n") + f'tl.to("#rm-n",{{opacity:1,duration:.1}},{t_rm:.3f});\n'
    + count_js("#rm-n", 1, 400000, t_rm, 1.1, 'Math.round(v).toLocaleString("en-US")+(v>399999?"+":"")') + rise("#rm-l", L("ramai", T("calon", 15)) - .25, 30, .3)
    + to("#rm-s", f'fill:"{RED}",stroke:"{RED}",duration:.4', L("ramai", T("calon", 15))))

# ------------------------------------------------------------------ 06 PODCAST
HASP = os.path.exists(os.path.join(ROOT, "assets", "photos", "fadhlina-sq.jpg"))
bars = "".join(f'<rect id="pd-w{i}" x="{70 + i*32.6:.0f}" y="-70" width="16" height="140" rx="8" fill="{BLUE2 if i % 5 else "#fff"}"/>' for i in range(29))
wjs = "".join(f'tl.fromTo("#pd-w{i}",{{scaleY:.12,transformOrigin:"50% 50%"}},{{scaleY:{.35 + .65 * abs(((i * 37) % 17) / 17 - .5) * 2:.2f},duration:{.22 + (i * 13 % 7) * .03:.2f},yoyo:true,repeat:23,ease:"sine.inOut"}},{(i % 6) * .04:.2f});' for i in range(29))
MIC = (f'<svg id="pd-mic" width="300" height="440" viewBox="-150 -220 300 440" fill="none" stroke="#fff" stroke-width="14" stroke-linecap="round"><rect x="-70" y="-205" width="140" height="240" rx="70" fill="{BLUE}"/>'
       '<path d="M-38 -140 H38 M-38 -95 H38 M-38 -50 H38" stroke-width="10" opacity=".75"/><path d="M-112 -40 C-112 110 112 110 112 -40 M0 75 V180 M-66 188 H66"/></svg>')
TOPV = '<div class="por" id="pd-mic" style="left:320px;top:390px;width:440px;height:440px;box-shadow:0 0 0 11px #2f6bff,0 0 140px rgba(47,107,255,.55)"><img src="../assets/photos/fadhlina-sq.jpg"></div>' if HASP else MIC
S["podcast"] = dict(css=(r"" if HASP else "#pd-mic { position:absolute; left:390px; top:390px; }") + r"""
#pd-wv { position:absolute; left:0; top:842px; } #pd-m { top:1010px; font-size:82px; letter-spacing:-3px; } #pd-q { top:1150px; }
""", html=f"""
<div class="kick">PODCAST STUDIO SEMBANG</div>{TOPV}
<svg id="pd-wv" width="1080" height="160" viewBox="0 -80 1080 160" data-layout-ignore>{bars}</svg>
<div class="c big" id="pd-m">MENTERI PENDIDIKAN</div>
<div class="c" id="pd-q"><span class="pill pr" style="font-size:42px;padding:24px 46px">DITANYA: LETAK JAWATAN?</span></div>
""", js=wjs + "\n" + 'tl.fromTo("#pd-mic",{scale:.8,opacity:0},{scale:1,opacity:1,duration:.4,ease:"back.out(2)"},.1);\n'
    + rise("#pd-m", L("podcast", T("menteri pendidikan", 18)), 40, .3) + pop("#pd-q", L("podcast", T("letak jawatan", 20)), 1.6))

# ------------------------------------------------------------------ 07 PILIHAN
t_dp = T("dia pilih")
S["pilih"] = dict(css=r"""
#root .op { position:absolute; inset:0; } #root .ol { position:absolute; left:112px; font:900 80px "Inter"; line-height:1; letter-spacing:-3px; } #root .os { position:absolute; left:112px; font:700 42px "Inter"; line-height:1.3; color:#c3cae0; }
#pl-ok { position:absolute; right:112px; top:826px; width:120px; height:120px; border-radius:50%; background:#2f6bff; box-shadow:0 0 0 6px #fff,0 0 60px #2f6bff; font:900 66px "Inter"; line-height:120px; text-align:center; } #pl-n { top:1180px; }
""", html=f"""
<div class="kick">JAWAPAN FADHLINA SIDEK</div>
<div class="op" id="pl-a"><div class="glass" style="left:60px;top:400px;width:960px;height:340px;border-color:rgba(229,72,77,.65)"></div><div class="ol" style="top:458px">LETAK JAWATAN</div><div class="os" id="pl-as" style="top:568px">“Mungkin jalan keluar<br>paling mudah”</div></div>
<div class="op" id="pl-b"><div class="glass" id="pl-bg" style="left:60px;top:790px;width:960px;height:340px;border-color:rgba(91,140,255,.65)"></div><div class="ol" style="top:848px">HADAP</div><div class="ol" style="top:950px;color:{BLUE2}">DAN BETULKAN</div><div id="pl-ok">✓</div></div>
<div class="note" id="pl-n">Studio Sembang, dilapor Malaysiakini 24 Dis 2026<br>(terjemahan daripada bahasa Inggeris)</div>
""", js=hide("#pl-a") + f'tl.fromTo("#pl-a",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},.3);\n' + rise("#pl-as", L("pilih", T("mungkin")), 24, .3) + rise("#pl-n", .8, 20, .3)
    + to("#pl-a", 'opacity:.32,duration:.3', L("pilih", t_dp)) + hide("#pl-b") + f'tl.fromTo("#pl-b",{{opacity:0,x:120}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},{L("pilih", t_dp) - .05:.3f});\n'
    + pop("#pl-ok", L("pilih", T("betulkan")), 1.8) + to("#pl-bg", 'boxShadow:"0 0 110px rgba(47,107,255,.6)",duration:.3', L("pilih", T("betulkan"))))

# ------------------------------------------------------------------ 08 MAAF
S["maaf"] = dict(css=r"""
#mf-q { position:absolute; left:120px; top:620px; width:840px; font:900 82px "Inter"; line-height:1.18; letter-spacing:-3px; } #mf-s { position:absolute; left:120px; top:960px; font:700 30px "Inter"; line-height:1.3; color:#8a93ad; }
""", html=f"""
<div class="kick">DIA DAH MINTA MAAF</div><div class="glass" style="left:60px;top:430px;width:960px;height:640px;border-color:rgba(91,140,255,.5)"></div>
<div style="position:absolute;left:112px;top:470px;font:900 190px Inter;line-height:1;color:{BLUE2}">“</div>
<div id="mf-q">Saya memohon maaf dengan setulus hati.</div><div id="mf-s">Fadhlina Sidek, dilapor BuzzKini / Harian Metro</div>
""", js=rise("#mf-q", .15, 40, .35))

# ------------------------------------------------------------------ 09 CCTV
t_ada = T("ada", 31); t_bud = T("budaya"); t_tak = T("tak ada", 32)
def cam(i, x, y):
    seats = "".join(f'<rect x="{40 + c*96}" y="{110 + r*62}" width="58" height="22" rx="5" fill="#3a4a7c"/>' for r in range(2) for c in range(4))
    return (f'<g transform="translate({x} {y})"><rect width="460" height="270" rx="22" fill="#0b1226" stroke="#5b8cff" stroke-width="5"/><g id="cc-v{i}">{seats}'
            f'<rect id="cc-l{i}" x="8" y="10" width="444" height="5" fill="#8fb0ff" opacity=".6"/><circle id="cc-r{i}" cx="38" cy="42" r="10" fill="{RED}"/><text x="60" y="53" font-family="Inter" font-weight="900" font-size="30" fill="#fff">CAM {i+1}</text></g></g>')
cams = "".join(cam(i, 70 + (i % 2) * 480, 400 + (i // 2) * 295) for i in range(4))
S["cctv"] = dict(css=r"""
#cc-s { position:absolute; left:0; top:0; } #cc-a { top:1040px; } #cc-b { top:1025px; font-size:72px; letter-spacing:-2px; } #cc-x { top:1115px; font-size:170px; letter-spacing:-6px; color:#e5484d; text-shadow:0 0 100px rgba(229,72,77,.7); }
""", html=f"""
<div class="kick">DAN DIA MENGAKU</div><svg id="cc-s" width="1080" height="1000" viewBox="0 0 1080 1000">{cams}</svg>
<div class="c" id="cc-a"><span class="pill pb" style="font-size:58px;padding:28px 60px">CCTV: ADA ✓</span></div>
<div class="c big" id="cc-b">BUDAYA MEMANTAU</div><div class="c big" id="cc-x">TAK ADA</div>
""", js="".join(f'tl.fromTo("#cc-l{i}",{{y:0}},{{y:245,duration:1.5,repeat:1,ease:"none"}},{i*.12:.2f});tl.fromTo("#cc-r{i}",{{opacity:1}},{{opacity:.1,duration:.35,yoyo:true,repeat:8}},0);' for i in range(4)) + "\n"
    + pop("#cc-a", L("cctv", T("cctv")), 1.5) + to("#cc-a", 'opacity:0,y:-30,duration:.15', L("cctv", t_bud) - .1) + rise("#cc-b", L("cctv", t_bud), 40, .3)
    + "".join(to(f"#cc-v{i}", 'opacity:.12,duration:.08', L("cctv", t_bud) + .35 + i * .2) for i in range(4)) + slam("#cc-x", L("cctv", t_tak), 2))

# ------------------------------------------------------------------ 10 INDIA / KOREA
ng = [("INDIA", "Soalan bocor", "25 Julai 2026", T("di india"), T("soalan bocor", 34), T("letak jawatan", 36)),
      ("KOREA SELATAN", "Peperiksaan kecoh", "22 November 2026", T("di korea"), T("peperiksaan", 38), T("letak jawatan", 39.9))]
S["luar"] = dict(css=r"""
#root .ng { position:absolute; inset:0; } #root .nn { position:absolute; left:112px; font:900 92px "Inter"; line-height:1; letter-spacing:-3px; } #root .ns { position:absolute; left:112px; font:700 48px "Inter"; line-height:1; color:#c3cae0; } #root .nd { position:absolute; left:112px; font:700 32px "Inter"; line-height:1; color:#8a93ad; }
#root .nt { position:absolute; left:0; right:0; text-align:center; } #root .nt span { display:inline-block; font:900 64px "Inter"; line-height:1; letter-spacing:1px; color:#e5484d; border:9px solid #e5484d; border-radius:22px; padding:20px 34px; background:rgba(10,8,14,.92); }
#ng-n { top:1290px; font-size:28px; }
""", html='<div class="kick">DI NEGARA LAIN</div>' + "".join(
    f'<div class="ng" id="ng-{i}"><div class="glass" style="left:60px;top:{400 + i*440}px;width:960px;height:400px"></div><div class="nn" style="top:{436 + i*440}px">{a}</div><div class="ns" id="ng-s{i}" style="top:{542 + i*440}px">{b}</div>'
    f'<div class="nd" style="top:{752 + i*440}px">Menteri Pendidikan · {d}</div><div class="nt" id="ng-t{i}" style="top:{604 + i*440}px"><span>LETAK JAWATAN</span></div></div>' for i, (a, b, d, *_ ) in enumerate(ng))
    + '<div class="note" id="ng-n">Sumber: France 24, The Korea Times</div>',
js="".join(hide(f"#ng-{i}") + f'tl.fromTo("#ng-{i}",{{opacity:0,x:{-120 if i == 0 else 120}}},{{opacity:1,x:0,duration:.35,ease:"power3.out"}},{max(.12, L("luar", t0) - .05):.3f});\n' + rise(f"#ng-s{i}", L("luar", t1), 24, .25)
    + hide(f"#ng-t{i}") + f'tl.fromTo("#ng-t{i}",{{opacity:0,scale:2.4,rotation:-10}},{{opacity:1,scale:1,rotation:-3,duration:.2,ease:"power4.in"}},{L("luar", t2) - .05:.3f});\n' for i, (_, _, _, t0, t1, t2) in enumerate(ng)))

# ------------------------------------------------------------------ 11 MALAYSIA (empty hall, one pupil)
def hdesk(x, y, s): return f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-80" y="-10" width="160" height="16" rx="4"/><path d="M-66 6 V96 M66 6 V96" stroke-width="9" fill="none" stroke-linecap="round"/></g>'
hall = ""
for r, (y, s, gap) in enumerate([(905, .42, 128), (960, .55, 168), (1035, .74, 226), (1140, 1.0, 306)]):
    k = int(700 / gap) + 1
    for c in range(-k, k + 1):
        if r == 3 and c == 0: continue
        hall += f'<g fill="#101a38" stroke="#33508f" stroke-width="3">{hdesk(540 + c * gap, y, s)}</g>'
S["malaysia"] = dict(css=r"""
#my-c { position:absolute; left:190px; top:560px; width:700px; height:860px; background:linear-gradient(rgba(200,216,255,.05),rgba(200,216,255,.5)); clip-path:polygon(43% 0,57% 0,100% 100%,0 100%); -webkit-mask-image:linear-gradient(#000 60%,transparent); mask-image:linear-gradient(#000 60%,transparent); }
#my-s { position:absolute; left:0; top:0; -webkit-mask-image:linear-gradient(#000 1280px,transparent 1410px); mask-image:linear-gradient(#000 1280px,transparent 1410px); }
#my-1 { top:400px; font-size:130px; letter-spacing:-5px; } #my-2 { top:395px; font-size:190px; letter-spacing:-8px; color:#e5484d; text-shadow:0 0 110px rgba(229,72,77,.7); } #my-3 { top:600px; }
""", html=f"""
<div class="kick">DI SINI</div><div id="my-c" data-layout-ignore></div>
<svg id="my-s" width="1080" height="1420" viewBox="0 0 1080 1420" data-layout-ignore>{hall}<g id="my-p">{person("my-b", 540, 1455, 1.28, "boy", "#050917", "#a9c2ff")}</g><g fill="#0d1738" stroke="#a9c2ff" stroke-width="4">{hdesk(540, 1215, 1.5)}</g></svg>
<div class="c big" id="my-1">MALAYSIA?</div><div class="c big" id="my-2">11 JAN</div><div class="c" id="my-3"><span class="pill pw" style="font-size:38px">MEREKA MASUK SEMULA</span></div>
""", js=pop("#my-1", max(.05, L("malaysia", T("malaysia"))), 1.3) + 'tl.fromTo("#my-c",{opacity:0},{opacity:1,duration:.9,ease:"sine.inOut"},.4);\n'
    + f'tl.fromTo("#my-p",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.6,ease:"power2.out"}},{L("malaysia", T("budak")):.3f});\n' + to("#my-b-h", 'y:16,duration:.9,ease:"sine.inOut"', L("malaysia", T("masuk")))
    + to("#my-1", 'opacity:0,y:-50,duration:.15', L("malaysia", T("11 januari")) - .12) + slam("#my-2", L("malaysia", T("11 januari")), 1.9) + pop("#my-3", L("malaysia", T("januari")), 1.4))

# ------------------------------------------------------------------ 12 AKHIR
t_mp, t_kk, t_lj = T("menteri patut"), T("kekal"), T("letak jawatan", 48)
S["akhir"] = dict(css=r"""
#root .ab { position:absolute; left:110px; width:120px; height:120px; border-radius:50%; box-shadow:0 0 0 5px #fff; font:900 64px "Inter"; line-height:120px; text-align:center; } #root .at { position:absolute; left:275px; font:900 76px "Inter"; line-height:1.05; letter-spacing:-3px; }
#ak-q { top:390px; font-size:92px; letter-spacing:-3px; } #ak-e { top:1240px; }
#ak-j1 { top:600px; font-size:150px; letter-spacing:-6px; } #ak-j2 { top:760px; font-size:104px; letter-spacing:-3px; color:#8a93ad; } #ak-j3 { top:880px; font-size:220px; letter-spacing:-9px; color:#5b8cff; text-shadow:0 0 110px rgba(47,107,255,.8); }
""", html=f"""
<div class="kick">SOALAN UNTUK KAU</div><div class="c big" id="ak-j1">JAWAB</div><div class="c big" id="ak-j2">DENGAN</div><div class="c big" id="ak-j3">JUJUR.</div><div class="c big" id="ak-q">MENTERI PATUT…</div>
<div id="ak-a" style="position:absolute;inset:0"><div class="glass" id="ak-ga" style="left:60px;top:530px;width:960px;height:300px;border-color:rgba(91,140,255,.7);box-shadow:0 0 70px rgba(47,107,255,.35)"></div><div class="ab" style="top:620px;background:{BLUE}">A</div><div class="at" style="top:600px">KEKAL DAN<br>BETULKAN</div></div>
<div id="ak-b" style="position:absolute;inset:0"><div class="glass" id="ak-gb" style="left:60px;top:870px;width:960px;height:300px;border-color:rgba(229,72,77,.7);box-shadow:0 0 70px rgba(229,72,77,.35)"></div><div class="ab" style="top:960px;background:{RED}">B</div><div class="at" style="top:940px">LETAK<br>JAWATAN</div></div>
<div class="c" id="ak-e"><span class="pill pw" style="font-size:36px">KOMEN A ATAU B ↓</span></div>
""", js=pop("#ak-j1", L("akhir", T("jawab", 44.9)) - .1, 1.4) + rise("#ak-j2", L("akhir", T("dengan", 45)), 30, .2) + slam("#ak-j3", L("akhir", T("jujur")), 1.8)
    + "".join(to(f"#ak-j{i}", 'opacity:0,y:-60,duration:.14', L("akhir", t_mp) - .16) for i in (1, 2, 3)) + rise("#ak-q", L("akhir", t_mp), 40, .3) + rise("#ak-a", L("akhir", t_kk) - .1, 60, .35) + rise("#ak-b", L("akhir", t_lj) - .1, 60, .35)
    + pop("#ak-e", L("akhir", VO_LEN) + .1, 1.5) + to("#ak-e", 'scale:1.06,duration:.45,yoyo:true,repeat:1,ease:"sine.inOut"', L("akhir", VO_LEN) + .7))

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
KEY_RED = {"bertembung", "bocor.", "kecoh.", "letak", "jawatan.", "jawatan?", "tak", "kena", "400", "11", "Januari."}
KEY_BLUE = {"Doakan", "Kaabah.", "umrah", "hadap", "betulkan.", "betulkan", "Fadhlina", "Sidek,", "CCTV", "maaf.", "kekal"}
def color(w):
    t = w["text"]
    if t == "tak" and w["start"] < 30: return None
    return RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("Fadhlina", "Sidek,"), ("11", "Januari."), ("letak", "jawatan."), ("letak", "jawatan?"), ("400", "ribu"), ("Studio", "Sembang,"), ("calon", "SPM"), ("Menteri", "Pendidikan"), ("ulang", "SPM"), ("jalan", "keluar"), ("dia", "juga")}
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
RED_ON = [(t_bt, .8), (ST["balik"], .3), (T("duduk"), .8), (ST["podcast"], 0), (T("letak jawatan", 20), .6), (t_dp, 0), (t_bud, .8), (ST["malaysia"], 0), (T("11 januari"), .8), (t_kk, .1), (t_lj, .6)]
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
  <div class="clk" id="clk-a"><i></i>SPM BOCOR</div>
  <div class="clk" id="clk-b"><i></i>ULANG 11 JAN</div>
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
tl.to("#clk-a",{{opacity:0,duration:.1}},{ST["ramai"]:.2f});
tl.fromTo("#clk-b",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{ST["ramai"] + .05:.2f});
tl.to("#clk-b",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},{T("11 januari"):.2f});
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
