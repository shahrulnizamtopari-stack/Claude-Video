#!/usr/bin/env python3
"""Build index.html + compositions/*.html for asb-pm-video ("Kenapa ASB Makin Kurang"), MERAH BIRU look
+ ASNB infographic clipping, line chart, ship animation, PM-era table. Builder pattern from siasatan-video/tools/build.py.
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
MERGE = {}
FIX = {"Okey,": "Okay,", "Comment,": "Komen,", "lah.": "la…"}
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

C_EMPAT = T("okay") - 0.1
C_FA = T("satu") - 0.1
C_BS = T("dua", after=13) - 0.1
C_BN = T("tiga") - 0.1
C_KR = T("empat", after=27) - 0.1
C_RK = T("tapi ni") - 0.1
C_GD = T("dan kalau") - 0.1
C_RD = T("so jujur") - 0.1
CUTS = [0.0, C_EMPAT, C_FA, C_BS, C_BN, C_KR, C_RK, C_GD, C_RD, TOTAL]
IDS = ["hook", "empat", "faedah", "besar", "bonus", "krisis", "rekod", "ganda", "rindu"]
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

# ------------------------------------------------------------------ 01 HOOK: 14 sen -> 6 sen, hilang mana?
t_14 = T("14"); t_skr = T("sekarang 6"); t_6 = T("6", after=t_skr); t_hil = T("hilang")
S["hook"] = dict(css=r"""
#hk-tag, #hk-tag2 { top:430px; }
#hk-n { top:540px; font:900 330px "Inter"; line-height:1; letter-spacing:-14px; text-shadow:0 0 110px rgba(47,107,255,.6); }
#hk-sen { top:880px; font:900 92px "Inter"; line-height:1; letter-spacing:16px; }
#hk-st { position:absolute; left:300px; top:1040px; width:480px; text-align:center; padding:16px 0; border:8px solid #e5484d; border-radius:22px; color:#e5484d; background:rgba(14,18,32,.75); font:900 76px "Inter"; line-height:1; box-shadow:0 0 50px rgba(229,72,77,.45); }
""", html='<div class="kick">AMANAH SAHAM BUMIPUTERA</div>'
    '<div class="c" id="hk-tag"><span class="pill pw" style="font-size:36px">DULU · 1990</span></div>'
    '<div class="c" id="hk-tag2"><span class="pill pb" style="font-size:36px">SEKARANG · 2026</span></div>'
    '<div class="c" id="hk-n">14</div><div class="c" id="hk-sen">SEN</div>'
    '<div id="hk-st">−8 SEN</div>',
js=hide("#hk-n") + 'tl.fromTo("#hk-n",{opacity:0,scale:1.6},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},' + f'{t_14 - .1:.2f});\n'
   + hide("#hk-sen") + rise("#hk-sen", t_14 + .2, 30, .3) + hide("#hk-tag") + pop("#hk-tag", .15, 1.5, .3)
   + f'tl.to("#hk-tag",{{opacity:0,duration:.1}},{t_skr - .1:.2f});\n'
   + hide("#hk-tag2") + pop("#hk-tag2", t_skr, 1.5, .3)
   + count_js("#hk-n", 14, 6, t_skr + .05, max(.4, t_6 - t_skr + .1), "Math.round(v)", "power2.in")
   + f'tl.fromTo("#hk-n",{{y:0}},{{y:24,duration:.12,yoyo:true,repeat:1}},{t_6 + .1:.2f});\n'
   + hide("#hk-st") + stamp("#hk-st", t_hil, -6))

# ------------------------------------------------------------------ 02 EMPAT: 4 sebab
t_4 = T("4 sebab")
TILES = [("1", "FAEDAH"), ("2", "SAIZ"), ("3", "BONUS"), ("4", "KRISIS")]
S["empat"] = dict(css=r"""
#root .tile { position:absolute; width:400px; height:300px; border-radius:32px; background:rgba(14,18,32,.82); border:2px solid rgba(255,255,255,.09); box-shadow:0 24px 70px rgba(0,0,0,.45); text-align:center; }
#root .tile b { display:block; margin-top:46px; font:900 130px "Inter"; line-height:1; color:#5b8cff; }
#root .tile span { display:block; margin-top:24px; font:900 34px "Inter"; line-height:1; letter-spacing:6px; }
""", html='<div class="kick">KENAPA MAKIN KURANG?</div>' + "".join(
    f'<div class="tile" id="em-{k}" style="left:{110 + (k % 2) * 460}px;top:{480 + (k // 2) * 350}px"><b>{n}</b><span>{w}</span></div>' for k, (n, w) in enumerate(TILES)),
js="".join(hide(f"#em-{k}") + pop(f"#em-{k}", L("empat", t_4) - .15 + k * .14, 1.4, .28) for k in range(4)))

# ------------------------------------------------------------------ 03 FAEDAH: FD 7% -> 2%
t_semua = T("semua"); t_dulu1 = T("dulu simpan"); t_7 = T("7"); t_skr2 = T("sekarang 2"); t_2p = T("2 peratus")
S["faedah"] = dict(css=r"""
#fa-h { top:400px; font:900 70px "Inter"; line-height:1.05; letter-spacing:-2px; }
#fa-a { position:absolute; left:200px; top:640px; width:260px; height:560px; border-radius:24px 24px 0 0; background:#5b6582; transform-origin:50% 100%; }
#fa-b { position:absolute; left:620px; top:1040px; width:260px; height:160px; border-radius:24px 24px 0 0; background:#e5484d; box-shadow:0 0 70px rgba(229,72,77,.5); transform-origin:50% 100%; }
#fa-an, #fa-bn, #fa-al, #fa-bl { position:absolute; width:340px; text-align:center; line-height:1; }
#fa-an { left:160px; top:550px; font:900 80px "Inter"; }
#fa-bn { left:580px; top:950px; font:900 80px "Inter"; color:#e5484d; }
#fa-al { left:160px; top:1225px; font:900 30px "Inter"; letter-spacing:3px; color:#8a93ad; }
#fa-bl { left:580px; top:1225px; font:900 30px "Inter"; letter-spacing:3px; }
#fa-src { top:1300px; font:700 28px "Inter"; color:#5b6582; }
""", html='<div class="kick">SEBAB 1 · KADAR FAEDAH</div><div class="c" id="fa-h">SEMUA PULANGAN<br><span style="color:#e5484d">TURUN</span></div>'
    '<div id="fa-a"></div><div id="fa-b"></div><div id="fa-an">7%</div><div id="fa-bn">2%</div>'
    '<div id="fa-al">FD DULU (1995–98)</div><div id="fa-bl">FD SEKARANG</div><div class="c" id="fa-src">FD 12 bulan: 6.9–8.6% (1995–98, BNM) · ±1.95% (2026)</div>',
js=hide("#fa-h") + rise("#fa-h", L("faedah", t_semua) - .1, 40, .35)
   + f'tl.to("#fa-h",{{opacity:0,y:-20,duration:.2}},{L("faedah", t_dulu1) - .25:.2f});\n'
   + f'tl.fromTo("#fa-a",{{scaleY:0}},{{scaleY:1,duration:.5,ease:"back.out(1.3)"}},{L("faedah", t_dulu1):.2f});\n'
   + hide("#fa-al") + 'tl.fromTo("#fa-al",{opacity:0},{opacity:1,duration:.3},' + f'{L("faedah", t_dulu1):.2f});\n'
   + hide("#fa-an") + pop("#fa-an", L("faedah", t_7), 1.6, .3)
   + f'tl.fromTo("#fa-b",{{scaleY:0}},{{scaleY:1,duration:.45,ease:"back.out(1.3)"}},{L("faedah", t_skr2):.2f});\n'
   + hide("#fa-bl") + 'tl.fromTo("#fa-bl",{opacity:0},{opacity:1,duration:.3},' + f'{L("faedah", t_skr2):.2f});\n'
   + hide("#fa-bn") + pop("#fa-bn", L("faedah", t_2p), 1.6, .3)
   + hide("#fa-src") + 'tl.fromTo("#fa-src",{opacity:0},{opacity:1,duration:.4},' + f'{L("faedah", t_2p) + .3:.2f});\n')

# ------------------------------------------------------------------ 04 BESAR: RM180 bilion, kapal besar vs bot laju
t_besar = T("besar", after=13); t_180 = T("180"); t_bil = T("bilion", after=t_180); t_kapal = T("kapal"); t_pecut = T("pecut")
SHIP = ('<svg id="bs-ship" style="position:absolute;left:0;top:0;overflow:visible" width="1080" height="1920"><g transform="translate(150,920)"><g id="bs-shipg">'
        '<path d="M0 120 L640 120 L590 230 L50 230 Z" fill="#2f6bff"/><rect x="0" y="112" width="640" height="14" fill="#5b8cff"/>'
        + "".join(f'<rect x="{40 + c * 72}" y="{120 - 50 * (r + 1)}" width="66" height="46" rx="4" fill="{["#1d2948", "#2a3352", "#3d4a75"][(c + r) % 3]}" stroke="#5b8cff" stroke-opacity=".35"/>'
                  for c in range(7) for r in range(2))
        + '<rect x="560" y="0" width="60" height="120" rx="6" fill="#eef0ff"/><rect x="568" y="14" width="44" height="12" fill="#2f6bff"/><rect x="568" y="34" width="44" height="12" fill="#2f6bff"/>'
        '</g></g>'
        '<g transform="translate(-260,1230)"><g id="bs-boat"><path d="M0 30 L170 30 L150 66 L18 66 Z" fill="#eef0ff"/><path d="M60 30 L80 4 L130 4 L140 30 Z" fill="#5b8cff"/>'
        '<path d="M-40 52 L-150 52 M-30 40 L-110 40 M-40 64 L-120 64" stroke="#5b8cff" stroke-width="5" stroke-linecap="round" opacity=".8"/><text x="85" y="110" text-anchor="middle" font-family="Inter" font-weight="900" font-size="30" letter-spacing="4" fill="#8a93ad">DANA KECIL</text></g></g>'
        + "".join(f'<path d="M{60 + k * 160} {1170 + (k % 2) * 14} q40 -18 80 0 t80 0" stroke="#5b8cff" stroke-opacity=".3" stroke-width="4" fill="none"/>' for k in range(6))
        + '</svg>')
S["besar"] = dict(css=r"""
#bs-n { top:410px; font:900 170px "Inter"; line-height:1; letter-spacing:-6px; text-shadow:0 0 80px rgba(47,107,255,.55); }
#bs-n small { font-size:80px; color:#5b8cff; vertical-align:66px; letter-spacing:-2px; margin-right:8px; }
#bs-b { top:600px; }
#bs-l1 { position:absolute; left:330px; top:850px; font:900 30px "Inter"; letter-spacing:4px; color:#5b8cff; }
#bs-l2 { position:absolute; left:640px; top:1320px; font:900 30px "Inter"; letter-spacing:4px; color:#8a93ad; }
""", html='<div class="kick">SEBAB 2 · ASB DAH GERGASI</div>'
    '<div class="c" id="bs-n"><small>RM</small><span id="bs-v">0</span></div>'
    '<div class="c" id="bs-b"><span class="pill pb" style="font-size:38px;padding:20px 46px">BILION +</span></div>'
    + SHIP + '<div id="bs-l1">ASB · KAPAL BESAR</div>',
js=hide("#bs-n") + 'tl.fromTo("#bs-n",{opacity:0,scale:1.3},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},' + f'{L("besar", t_besar) - .3:.2f});\n'
   + count_js("#bs-v", 0, 180, L("besar", T("duit")), max(.6, t_bil - T("duit")), "Math.round(v)")
   + hide("#bs-b") + pop("#bs-b", L("besar", t_bil), 1.5, .3)
   + hide("#bs-ship") + f'tl.fromTo("#bs-ship",{{opacity:0,y:60}},{{opacity:1,y:0,duration:.45,ease:"power3.out"}},{L("besar", t_bil) + .4:.2f});\n'
   + f'tl.fromTo("#bs-shipg",{{x:-40}},{{x:40,duration:{max(1, ST["besar"] + 7.9 - t_bil):.2f},ease:"none"}},{L("besar", t_bil) + .4:.2f});\n'
   + f'tl.fromTo("#bs-shipg",{{rotation:-.6}},{{rotation:.6,duration:.9,yoyo:true,repeat:5,ease:"sine.inOut",transformOrigin:"50% 100%"}},{L("besar", t_bil) + .4:.2f});\n'
   + hide("#bs-l1") + 'tl.fromTo("#bs-l1",{opacity:0},{opacity:1,duration:.3},' + f'{L("besar", t_kapal):.2f});\n'
   + f'tl.fromTo("#bs-boat",{{x:0}},{{x:1500,duration:1.1,ease:"power2.in"}},{L("besar", t_pecut) - .8:.2f});\n'
)

# ------------------------------------------------------------------ 05 BONUS: 6 sen (1990) -> 0.55 sen (2025)
t_kecut = T("kecut"); t_dulu2 = T("dulu bonus"); t_6b = T("6", after=t_dulu2); t_lepas = T("tahun lepas"); t_tak = T("tak sampai")
U, BASE = 50, 1200
def bar(bid, x, div, bon):
    hd, hb = div * U, bon * U
    return (f'<div id="{bid}-d" style="position:absolute;left:{x}px;top:{BASE - hd}px;width:240px;height:{hd}px;background:#2a3352;border-radius:0 0 0 0;transform-origin:50% 100%"></div>'
            f'<div id="{bid}-b" style="position:absolute;left:{x}px;top:{BASE - hd - hb}px;width:240px;height:{max(hb, 4)}px;background:#2f6bff;border-radius:18px 18px 0 0;box-shadow:0 0 60px rgba(47,107,255,.55);transform-origin:50% 100%"></div>')
S["bonus"] = dict(css=r"""
#root .bl { position:absolute; width:300px; text-align:center; line-height:1; }
#bn-ln { position:absolute; left:120px; top:1200px; width:840px; border-top:3px solid rgba(255,255,255,.15); }
#bn-p { top:1300px; }
""", html='<div class="kick">SEBAB 3 · BONUS DAH KECUT</div>' + bar("bn-a", 190, 8, 6) + bar("bn-b", 650, 5.2, .55) + '<div id="bn-ln"></div>'
    + f'<div class="bl" id="bn-at" style="left:160px;top:{BASE - 700 - 100}px;font:900 64px Inter;color:#5b8cff">+6.00</div>'
    + f'<div class="bl" id="bn-ad" style="left:160px;top:{BASE - 200 - 18}px;font:900 34px Inter;color:#8a93ad">DIVIDEN 8.00</div>'
    + f'<div class="bl" id="bn-bt" style="left:620px;top:{BASE - 288 - 100}px;font:900 64px Inter;color:#e5484d">+0.55</div>'
    + f'<div class="bl" id="bn-bd" style="left:620px;top:{BASE - 130 - 18}px;font:900 34px Inter;color:#8a93ad">DIVIDEN 5.20</div>'
    + '<div class="bl" style="left:160px;top:1225px;font:900 34px Inter;letter-spacing:4px">1990</div>'
    + '<div class="bl" id="bn-by" style="left:620px;top:1225px;font:900 34px Inter;letter-spacing:4px">2025</div>'
    + '<div class="c" id="bn-p" style="top:1300px"><span class="pill pr" style="font-size:36px">BONUS: TAK SAMPAI 1 SEN</span></div>',
js='tl.fromTo("#bn-a-d",{scaleY:0},{scaleY:1,duration:.4,ease:"power3.out"},.1);\n'
   + hide("#bn-ad") + 'tl.fromTo("#bn-ad",{opacity:0},{opacity:1,duration:.3},.4);\n'
   + f'tl.fromTo("#bn-a-b",{{scaleY:0}},{{scaleY:1,duration:.45,ease:"back.out(1.4)"}},{L("bonus", t_dulu2):.2f});\n'
   + hide("#bn-at") + pop("#bn-at", L("bonus", t_6b) - .05, 1.6, .3)
   + hide("#bn-b-d") + hide("#bn-by") + hide("#bn-bd")
   + f'tl.fromTo("#bn-b-d",{{opacity:1,scaleY:0}},{{opacity:1,scaleY:1,duration:.4,ease:"power3.out"}},{L("bonus", t_lepas) - .2:.2f});\n'
   + f'tl.fromTo("#bn-by,#bn-bd",{{opacity:0}},{{opacity:1,duration:.3}},{L("bonus", t_lepas) - .1:.2f});\n'
   + hide("#bn-b-b") + f'tl.fromTo("#bn-b-b",{{opacity:1,scaleY:0}},{{opacity:1,scaleY:1,duration:.3}},{L("bonus", t_tak):.2f});\n'
   + hide("#bn-bt") + pop("#bn-bt", L("bonus", t_tak), 1.6, .3)
   + hide("#bn-p") + stamp("#bn-p", L("bonus", t_tak) + .5, -3))

# ------------------------------------------------------------------ 06 KRISIS: line chart 1990-2026, 1998 + Covid
t_krisis = T("krisis"); t_covid = T("covid"); t_5 = T("5 sen")
HIST = [14, 12.5, 12.5, 13.5, 14, 13, 13.25, 11.5, 10.5, 12, 11.75, 10, 9, 9.25, 9.25, 9, 8.55, 9, 8.75, 8.55, 8.75, 8.8, 8.9, 8.7, 8.5,
        7.75, 7.25, 8.25, 7, 5.5, 5, 5, 5.1, 5.25, 5.75, 5.75, 6]
X0, X1, Y0, Y1 = 120, 960, 1230, 560   # 4 sen -> Y0, 15 sen -> Y1
px = lambda i: X0 + (X1 - X0) * i / (len(HIST) - 1)
py = lambda v: Y0 - (Y0 - Y1) * (v - 4) / 11
pts = " ".join(f"{px(i):.1f},{py(v):.1f}" for i, v in enumerate(HIST))
plen = sum(((px(i + 1) - px(i)) ** 2 + (py(HIST[i + 1]) - py(HIST[i])) ** 2) ** .5 for i in range(len(HIST) - 1))
CHART = (f'<svg style="position:absolute;left:0;top:0;overflow:visible" width="1080" height="1920">'
         + "".join(f'<line x1="{X0}" x2="{X1}" y1="{py(v):.0f}" y2="{py(v):.0f}" stroke="rgba(255,255,255,.07)" stroke-width="2"/>'
                   f'<text x="{X0 - 16}" y="{py(v) + 10:.0f}" text-anchor="end" font-family="Inter" font-weight="900" font-size="28" fill="#5b6582">{v}</text>' for v in (5, 10, 15))
         + f'<polyline id="kr-line" points="{pts}" fill="none" stroke="#5b8cff" stroke-width="7" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{plen:.0f}" stroke-dashoffset="{plen:.0f}"/>'
         + f'<circle id="kr-d98" cx="{px(8):.1f}" cy="{py(10.5):.1f}" r="16" fill="#e5484d"/>'
         + f'<circle id="kr-d20" cx="{px(30):.1f}" cy="{py(5):.1f}" r="20" fill="#e5484d"/>'
         + "".join(f'<text x="{px(i):.0f}" y="{Y0 + 50}" text-anchor="middle" font-family="Inter" font-weight="900" font-size="28" fill="#5b6582">{1990 + i}</text>' for i in (0, 10, 20, 30, 36))
         + '</svg>')
S["krisis"] = dict(css=r"""
#kr-l98 { position:absolute; left:340px; top:600px; }
#kr-l20 { position:absolute; left:330px; top:1080px; }
""", html='<div class="kick">SEBAB 4 · KENA HENTAM KRISIS</div>' + CHART
    + '<div id="kr-l98"><span class="pill pr" style="font-size:28px;padding:14px 26px">1998 · KRISIS ASIA</span></div>'
    + '<div id="kr-l20"><span class="pill pr" style="font-size:30px;padding:16px 28px">2020 · COVID · 5 SEN</span></div>',
js=f'tl.fromTo("#kr-line",{{strokeDashoffset:{plen:.0f}}},{{strokeDashoffset:0,duration:{max(1.2, t_covid - ST["krisis"] - .1):.2f},ease:"power1.inOut"}},.1);\n'
   + hide("#kr-d98") + f'tl.fromTo("#kr-d98",{{opacity:0,scale:2.4}},{{opacity:1,scale:1,duration:.3,svgOrigin:"{px(8):.1f} {py(10.5):.1f}"}},{L("krisis", t_krisis):.2f});\n'
   + hide("#kr-l98") + pop("#kr-l98", L("krisis", t_krisis) + .1, 1.4, .3)
   + hide("#kr-d20") + f'tl.fromTo("#kr-d20",{{opacity:0,scale:2.6}},{{opacity:1,scale:1,duration:.3,svgOrigin:"{px(30):.1f} {py(5):.1f}"}},{L("krisis", t_covid) + .1:.2f});\n'
   + f'tl.to("#kr-d20",{{scale:1.5,duration:.2,yoyo:true,repeat:1,svgOrigin:"{px(30):.1f} {py(5):.1f}"}},{L("krisis", t_5):.2f});\n'
   + hide("#kr-l20") + stamp("#kr-l20", L("krisis", t_5) - .1, -3))

# ------------------------------------------------------------------ 07 REKOD: RM11.3 bilion, paling banyak
t_bayar = T("bayar"); t_11 = T("11"); t_bil2 = T("bilion", after=t_11); t_paling = T("paling banyak")
S["rekod"] = dict(css=r"""
#rk-n { top:400px; font:900 160px "Inter"; line-height:1; letter-spacing:-6px; text-shadow:0 0 80px rgba(47,107,255,.55); }
#rk-n small { font-size:80px; color:#5b8cff; vertical-align:56px; letter-spacing:-2px; margin-right:6px; }
#rk-b { top:580px; }
#rk-card { position:absolute; left:250px; top:690px; width:580px; padding:12px; background:#fff; border-radius:12px; box-shadow:0 30px 90px rgba(0,0,0,.6); transform:rotate(1.5deg); }
#rk-card img { display:block; width:556px; border-radius:6px; }
#rk-cred { position:absolute; left:250px; top:1245px; width:580px; text-align:right; font:700 28px "Inter"; color:#5b6582; }
#rk-p { top:1300px; }
#rk-h { top:700px; font:900 110px "Inter"; line-height:1.05; letter-spacing:-3px; }
""", html='<div class="kick">TAPI NI RAMAI TAK TAHU</div>'
    '<div class="c" id="rk-h">TAPI<br><span style="color:#5b8cff">NI…</span></div>'
    '<div class="c" id="rk-n"><small>RM</small><span id="rk-v">0.0</span></div>'
    '<div class="c" id="rk-b"><span class="pill pb" style="font-size:38px;padding:20px 46px">BILION · 2026</span></div>'
    '<div id="rk-card"><img src="../assets/news/asnb-trend.jpg"></div><div id="rk-cred">Infografik: ASNB (via Kosmo!)</div>'
    '<div class="c" id="rk-p"><span class="pill pw" style="font-size:34px">PALING BANYAK DALAM SEJARAH</span></div>',
js=hide("#rk-h") + pop("#rk-h", .25, 1.4, .3) + f'tl.to("#rk-h",{{opacity:0,scale:.9,duration:.2}},{L("rekod", t_bayar) - .45:.2f});\n' + hide("#rk-n") + 'tl.fromTo("#rk-n",{opacity:0,scale:1.3},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},' + f'{L("rekod", t_bayar) - .2:.2f});\n'
   + count_js("#rk-v", 0, 11.3, L("rekod", t_11) - .3, max(.6, t_bil2 - t_11 + .3), "v.toFixed(1)")
   + hide("#rk-b") + pop("#rk-b", L("rekod", t_bil2), 1.5, .3)
   + 'tl.fromTo("#rk-card",{opacity:0,y:120,rotation:8},{opacity:1,y:0,rotation:1.5,duration:.5,ease:"back.out(1.4)"},' + f'{L("rekod", t_bil2) + .2:.2f});\n'
   + hide("#rk-cred") + 'tl.fromTo("#rk-cred",{opacity:0},{opacity:1,duration:.3},' + f'{L("rekod", t_bil2) + .6:.2f});\n'
   + hide("#rk-p") + stamp("#rk-p", L("rekod", t_paling) + .1, -2))

# ------------------------------------------------------------------ 08 GANDA: banding FD, sekarang 3x, dulu 2x
t_band = T("banding"); t_3 = T("3 kali"); t_dulu3 = T("dulu 2"); t_2k = T("2 kali")
def row(rid, y, lab, asb, fd, x, hot):
    col = "#2f6bff" if hot else "#2a3352"
    return (glass(f"{rid}-g", 90, y, 900, 300, f"border-color:{'rgba(91,140,255,.6)' if hot else 'rgba(255,255,255,.09)'}")
            + f'<div id="{rid}-l" style="position:absolute;left:140px;top:{y + 40}px;font:900 30px Inter;letter-spacing:5px;color:{"#5b8cff" if hot else "#8a93ad"};line-height:1">{lab}</div>'
            + f'<div id="{rid}-a" style="position:absolute;left:140px;top:{y + 110}px;font:900 40px Inter;line-height:1.5;color:#eef0ff">ASB {asb}<br><span style="color:#8a93ad">FD {fd}</span></div>'
            + f'<div id="{rid}-x" style="position:absolute;right:140px;top:{y + 70}px;padding:24px 40px;border-radius:30px;background:{col};font:900 120px Inter;line-height:1;{"box-shadow:0 0 70px rgba(47,107,255,.55)" if hot else "color:#8a93ad"}">{x}</div>')
S["ganda"] = dict(css="", html='<div class="kick">BANDING FD</div>'
    + row("gd-s", 470, "SEKARANG · 2026", "6.00 sen", "±1.95%", "3X", True)
    + row("gd-d", 830, "DULU · 1995", "13.00 sen", "6.89%", "2X", False),
js=rise("#gd-s-g,#gd-s-l,#gd-s-a", L("ganda", t_band) - .1, 50, .4)
   + hide("#gd-s-x") + pop("#gd-s-x", L("ganda", t_3), 1.7, .32)
   + hide("#gd-d-g") + hide("#gd-d-l") + hide("#gd-d-a") + rise("#gd-d-g,#gd-d-l,#gd-d-a", L("ganda", t_dulu3) - .2, 50, .4)
   + hide("#gd-d-x") + pop("#gd-d-x", L("ganda", t_2k), 1.4, .3))

# ------------------------------------------------------------------ 09 RINDU: purata ikut zaman PM + komen
t_zaman = T("zaman"); t_rindu = T("rindu"); t_kom = T("komen")
ERA = [("MAHATHIR (1)", "1990–2002", 12.1), ("PAK LAH", "2003–08", 9.0), ("NAJIB", "2009–17", 8.4), ("MAHATHIR (2)", "2018–19", 6.3),
       ("MUHYIDDIN", "2020", 5.0), ("ISMAIL SABRI", "2021", 5.0), ("ANWAR", "2022–26", 5.6)]
rows_h, rows_js = "", ""
for k, (nm, yr, v) in enumerate(ERA):
    y = 430 + k * 112
    rows_h += (f'<div id="rd-{k}" style="position:absolute;left:90px;top:{y}px;width:900px;height:96px;border-radius:24px;background:rgba(14,18,32,.82);border:2px solid rgba(255,255,255,.09)">'
               f'<div style="position:absolute;left:30px;top:16px;font:900 32px Inter;line-height:1">{nm}</div>'
               f'<div style="position:absolute;left:30px;top:60px;font:700 28px Inter;line-height:1;color:#5b6582;letter-spacing:2px">{yr}</div>'
               f'<div style="position:absolute;left:440px;top:34px;width:{v / 12.1 * 280:.0f}px;height:28px;border-radius:14px;background:{"#2f6bff" if k == 0 else "#3d4a75"}"></div>'
               f'<div style="position:absolute;right:30px;top:28px;font:900 40px Inter;line-height:1;color:{"#5b8cff" if k == 0 else "#eef0ff"}">{v:.1f}</div></div>')
    rows_js += hide(f"#rd-{k}") + f'tl.fromTo("#rd-{k}",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.3,ease:"power3.out"}},{L("rindu", t_zaman) - .3 + k * .12:.2f});\n'
S["rindu"] = dict(css=r"""
#rd-note { top:1240px; font:700 26px "Inter"; color:#5b6582; line-height:1.35; }
#rd-p { top:1320px; }
""", html='<div class="kick">PURATA ASB IKUT ZAMAN PM (SEN)</div>' + rows_h
    + '<div class="c" id="rd-note">dividen + bonus · ikut PM masa pengumuman Disember</div>'
    + '<div class="c" id="rd-p"><span class="pill pr" style="font-size:40px;padding:24px 52px">KOMEN ↓ JANGAN GADUH</span></div>',
js=rows_js + hide("#rd-note") + 'tl.fromTo("#rd-note",{opacity:0},{opacity:1,duration:.4},' + f'{L("rindu", t_zaman) + .8:.2f});\n'
   + hide("#rd-p") + pop("#rd-p", L("rindu", t_kom), 1.6, .35)
   + f'tl.fromTo("#rd-p",{{scale:1}},{{scale:1.06,duration:.45,yoyo:true,repeat:3,ease:"sine.inOut"}},{L("rindu", t_kom) + .6:.2f});\n')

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
KEY_RED = {"14", "Hilang", "mana?", "kurang", "2", "kecut.", "krisis.", "Covid", "teruk.", "5", "rindu?"}
KEY_BLUE = {"6.", "7", "180", "bilion.", "besar.", "6", "11", "bilion", "sejarah.", "3", "ganda."}
def color(w):
    t, s = w["text"], w["start"]
    if t == "2" and s > 40: return None
    if t == "peratus" and 12 < s < 12.5: return RED
    if t == "peratus." and 10 < s < 11.5: return BLUE2
    if t in ("1", "sen") and 26 < s < 27: return RED
    if t == "sen" and 32 < s < 33: return RED
    if t in ("Paling", "banyak") and s > 37: return BLUE2
    if t == "kali" and 41.5 < s < 42.2: return BLUE2
    if t == "sen." and s < 2: return RED
    return RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("180", "bilion."), ("11", "bilion"), ("2", "peratus"), ("7", "peratus."), ("3", "kali"), ("kali", "ganda."), ("1", "sen"), ("5", "sen"), ("6", "sen.")}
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
RED_ON = [(t_hil, .5), (C_FA, .2), (t_skr2, .45), (C_BS, 0), (t_kecut, .45), (C_KR, .55), (C_RK, 0), (C_RD, .35)]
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
  <div id="topbar"><i></i>ASB · DULU VS SEKARANG</div>
  <div class="clk" id="clk-c"><i></i>−8 SEN</div>
  <div class="clk" id="clk-a"><i></i>RM11.3B · REKOD</div>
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
tl.fromTo("#clk-c",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{t_hil + .3:.2f});
tl.to("#clk-c",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},{t_5:.2f});
tl.to("#clk-c",{{opacity:0,duration:.1}},{C_RK:.2f});
tl.fromTo("#clk-a",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{t_bil2 + .1:.2f});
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
