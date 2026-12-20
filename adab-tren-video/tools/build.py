#!/usr/bin/env python3
"""Build index.html + compositions/*.html for adab-tren-video ("Bukan Trampolin" / 10 adab dalam tren), MERAH BIRU look.
Builder pattern from ecrl-video/tools/build.py. Caption words come from the SCRIPT paragraph (script spelling), aligned to
the whisper transcript with difflib; beat times via T("phrase").
"""
import difflib, json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                               os.path.join(ROOT, "assets", "voiceover.mp3")], capture_output=True, text=True).stdout)
TOTAL = round(VO_LEN + 2.4, 2)

# ------------------------------------------------------------------ script ↔ transcript alignment
SCRIPT = re.search(r"## Versi satu perenggan.*?\n\n(.+?)\n", open(os.path.join(ROOT, "SCRIPT.md")).read(), re.S).group(1)
SCRIPT = SCRIPT.replace("Tu tempat", "Itu tempat").replace("lepas tu kita", "lepas itu kita")  # as spoken
tw = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
tw = tw.get("words", tw) if isinstance(tw, dict) else tw
TW = [dict(text=w["text"].strip(), start=w["start"], end=w["end"]) for w in tw if w["text"].strip()]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
NUM = {"50": "limapuluh", "10": "sepuluh"}
SW = SCRIPT.split()
a = [norm(w) for w in SW]
b_ = [NUM.get(norm(w["text"]), norm(w["text"])) for w in TW]
# "Lima puluh" is one token "50" in the transcript: compare script joined pairs too
RAW = [None] * len(SW)
sm = difflib.SequenceMatcher(None, a, b_, autojunk=False)
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == "equal":
        for k in range(i2 - i1):
            RAW[i1 + k] = dict(text=SW[i1 + k], start=TW[j1 + k]["start"], end=TW[j1 + k]["end"])
    elif op in ("replace", "delete") and j2 > j1:
        t0, t1 = TW[j1]["start"], TW[j2 - 1]["end"]; n = i2 - i1
        lens = [max(1, len(a[i])) for i in range(i1, i2)]; tot = sum(lens); acc = 0
        for k in range(n):
            s = t0 + (t1 - t0) * acc / tot; acc += lens[k]; e = t0 + (t1 - t0) * acc / tot
            RAW[i1 + k] = dict(text=SW[i1 + k], start=round(s, 3), end=round(e, 3))
for i in range(len(RAW)):   # words the transcript dropped: squeeze between neighbours
    if RAW[i] is None:
        p = RAW[i - 1]["end"] if i else 0.0
        nx = next((RAW[j]["start"] for j in range(i + 1, len(RAW)) if RAW[j]), p + .3)
        RAW[i] = dict(text=SW[i], start=p, end=max(p + .05, nx))
TOK = [norm(w["text"]) for w in RAW]
def T(phrase, after=0.0, end=False):
    ps = [norm(p) for p in phrase.split()]
    for i in range(len(TOK) - len(ps) + 1):
        if RAW[i]["start"] + 1e-6 < after: continue
        if all(TOK[i + k].startswith(p) for k, p in enumerate(ps)):
            return RAW[i + len(ps) - 1]["end"] if end else RAW[i]["start"]
    raise SystemExit(f"phrase not found: {phrase!r} after {after}")

NUMW = ["satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "lapan", "sembilan", "sepuluh"]
C_WATAK = T("ada budak") - 0.1
C_TIKTOK = T("okey") - 0.1
C_ITEM = []
_after = T("jangan buat")
for w in NUMW:
    t = T(w, after=_after); C_ITEM.append(t - 0.1); _after = t + .1
C_AJAR = T("budak memang") - 0.1
C_END = T("tren dah") - 0.1
CUTS = [0.0, C_WATAK, C_TIKTOK] + C_ITEM + [C_AJAR, C_END, TOTAL]
IDS = ["hook", "watak", "tiktok"] + [f"i{n}" for n in range(1, 11)] + ["ajar", "akhir"]
SCENES = [(i, round(CUTS[k], 3), round(CUTS[k + 1] - CUTS[k], 3)) for k, i in enumerate(IDS)]
ST = {sid: st for sid, st, _ in SCENES}
DU = {sid: du for sid, _, du in SCENES}
def L(sid, t): return round(max(0.02, t - ST[sid]), 3)

BLUE, BLUE2, RED, INK, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
SKIN = "#e6cdb6"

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
#root .h { position:absolute; left:50px; right:50px; text-align:center; font:900 76px "Inter"; line-height:1.04; letter-spacing:-2px; }
#root .xb, #root .tk { position:absolute; border-radius:50%; color:#fff; text-align:center; font-family:"Inter"; font-weight:900; }
#root .xb { background:#e5484d; box-shadow:0 0 0 6px #fff,0 0 40px #e5484d; }
#root .tk { background:#2f6bff; box-shadow:0 0 0 6px #fff,0 0 40px #2f6bff; }
"""

def pop(sel, t, s=1.35, d=.32):
    return f'tl.fromTo("{sel}",{{opacity:0,scale:{s}}},{{opacity:1,scale:1,duration:{d},ease:"back.out(2.2)"}},{t:.3f});\n'
def rise(sel, t, y=60, d=.45):
    return f'tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"power3.out"}},{t:.3f});\n'
def stamp(sel, t, rot=-6):
    return f'tl.fromTo("{sel}",{{opacity:0,scale:2.2,rotation:{rot - 6}}},{{opacity:1,scale:1,rotation:{rot},duration:.22,ease:"power4.in"}},{t:.3f});\n'
def hide(sel): return f'tl.set("{sel}",{{opacity:0}},0);\n'
def count_js(sel, a_, b2, t, d, fmt, ease="power2.out"):
    return (f'{{const el=document.querySelector("{sel}");const o={{v:{a_}}};'
            f'tl.fromTo(o,{{v:{a_}}},{{v:{b2},duration:{d},ease:"{ease}",onUpdate:()=>{{const v=o.v;el.textContent={fmt};}}}},{t:.3f});}}\n')
def wobble(sel, t, d, prop, amt, period):
    n = max(1, int(d / period) * 2 - 1)
    lo, hi = (1 - amt, 1 + amt) if prop == "scale" else (-amt, amt)
    return f'tl.fromTo("{sel}",{{{prop}:{lo}}},{{{prop}:{hi},duration:{period/2:.3f},yoyo:true,repeat:{n},ease:"sine.inOut"}},{t:.3f});\n'

# ------------------------------------------------------------------ icons (line art, drawable)
SA = 'fill="none" stroke="#fff" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"'
SEAT = '<path d="M30 18h24a6 6 0 0 1 6 6v30H30a6 6 0 0 1-6-6V24a6 6 0 0 1 6-6z"/><path d="M24 56h40a5 5 0 0 1 5 5v4H24z"/>'
ICON = {
    1: f'{SEAT}<path d="M46 66v14M34 84h24"/><path d="M12 42a38 30 0 0 0 10 26M88 42a38 30 0 0 1-10 26"/><path d="M8 62l14 6 2-14M92 62l-14 6-2-14"/>',
    2: '<path d="M14 24h26v36H14zM58 24h26v36H58z"/><path d="M10 60h34v8H10zM54 60h34v8H54z"/><path d="M18 68v14M36 68v14M62 68v14M80 68v14"/>',
    3: '<path d="M22 52h28a5 5 0 0 1 5 5v24H22z"/><path d="M22 52V30"/><path d="M40 84v8"/><circle cx="58" cy="12" r="7"/><path d="M58 20l-4 18M54 38l-10 10M54 38l10 6M57 26l-12-4M57 26l14 6"/><path d="M76 46l8-4M78 54l9 0"/>',
    4: '<path d="M16 30l34-14 14 34-30 12z"/><path d="M64 50c6 4 8 10 6 16"/><path d="M48 78c10-4 30-4 40 2-10 6-30 6-40-2z"/><path d="M70 66v4"/>',
    5: '<path d="M18 22h28a6 6 0 0 1 6 6v44H18z"/><path d="M18 72h48v10H18z"/><path d="M56 44l20-14 14 18-20 14z"/><path d="M40 50c4 4 8 0 12 4"/>',
    6: '<path d="M58 84V68c8-2 12-6 12-12l6-4-6-6c0-18-12-30-30-30S12 28 12 46c0 12 6 20 14 24v14"/><path d="M80 36l10-6M82 48h12M80 60l10 6"/>',
    7: '<path d="M8 48h16v18H8zM76 48h16v18H76z"/><path d="M12 66v14M88 66v14"/><circle cx="52" cy="12" r="7"/><path d="M50 22l-6 26 10 12-4 22M46 40l-12 8M50 26l14 14M44 48l-10 30"/><path d="M26 88c14 6 34 6 48 0" stroke-dasharray="4 8"/>',
    8: '<path d="M10 60c0-14 10-22 24-22s24 8 24 22z"/><path d="M8 66h52M10 74h48v6H10z"/><path d="M66 32h22l-4 52H70z"/><path d="M78 32l6-18 8-2"/><circle cx="64" cy="82" r="8"/>',
    9: '<rect x="8" y="24" width="64" height="48" rx="8"/><path d="M34 38l16 10-16 10z"/><path d="M80 38c4 6 4 14 0 20M88 32c7 10 7 22 0 32"/>',
    10: '<path d="M14 22h20a6 6 0 0 1 6 6v34H14z"/><path d="M14 62h60v12H14z"/><path d="M40 56l28-16c6-4 12-2 14 4l6 10c2 4-2 8-6 8H44"/><path d="M62 44l4 8M70 40l4 8"/>',
}
def icon(n, x, y, size, col="#fff", iid=None, draw=False):
    body = ICON[n]
    if draw:
        body = re.sub(r"<(path|circle|rect)(?![^>]*stroke-dasharray)", r'<\1 class="dr" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"', body)
    idattr = f' id="{iid}"' if iid else ""
    return (f'<svg{idattr} style="position:absolute;left:{x}px;top:{y}px;overflow:visible" width="{size}" height="{size}" viewBox="0 0 100 100">'
            f'<g {SA.replace("#fff", col)}>{body}</g></svg>')

# ------------------------------------------------------------------ 2D people
def kid_svg(kid_id):
    return (f'<svg id="{kid_id}" style="position:absolute;overflow:visible" width="220" height="300" viewBox="0 0 220 300">'
            f'<g id="{kid_id}-b"><circle cx="110" cy="52" r="36" fill="{SKIN}"/><path d="M78 40c4-22 56-26 64 2-14-8-46-8-64-2z" fill="#20263a"/>'
            '<circle cx="98" cy="54" r="4" fill="#15171c"/><circle cx="122" cy="54" r="4" fill="#15171c"/>'
            '<path d="M96 68q14 16 28 0z" fill="#15171c"/>'
            '<path d="M80 96h60l6 84H74z" fill="#fff"/>'
            f'<path id="{kid_id}-al" d="M80 104L40 60" stroke="{SKIN}" stroke-width="16" stroke-linecap="round"/>'
            f'<path id="{kid_id}-ar" d="M140 104l40-44" stroke="{SKIN}" stroke-width="16" stroke-linecap="round"/>'
            '<path d="M92 178l-22 70M128 178l22 70" stroke="#20263a" stroke-width="20" stroke-linecap="round"/>'
            f'<path d="M52 246h34v18H46zM134 246h34l6 18h-40z" fill="{RED}"/></g></svg>')
def seat_html(x, y, s=1.0, sid=""):
    w, h = 170 * s, 250 * s
    return (f'<div id="{sid}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h*.72:.0f}px;border-radius:{26*s:.0f}px {26*s:.0f}px 10px 10px;background:{BLUE};'
            f'box-shadow:inset 0 -10px 0 rgba(0,0,0,.2),0 0 40px rgba(47,107,255,.35)"><div style="position:absolute;left:18%;right:18%;top:8%;height:22%;border-radius:8px;background:rgba(255,255,255,.75)"></div></div>'
            f'<div style="position:absolute;left:{x-10*s:.0f}px;top:{y+h*.66:.0f}px;width:{w+20*s:.0f}px;height:{h*.2:.0f}px;border-radius:12px;background:#1f4fd6"></div>')
def passenger_svg(pid):
    return (f'<svg id="{pid}" style="position:absolute;overflow:visible" width="170" height="250" viewBox="0 0 150 220">'
            f'<path d="M30 220c0-60 20-120 45-120s45 60 45 120z" fill="#8a93ad"/>'
            f'<circle cx="75" cy="50" r="34" fill="{SKIN}"/><path d="M42 44c2-30 62-34 68 0-18-10-50-10-68 0z" fill="#3a3f52"/>'
            f'<g id="{pid}-calm"><path d="M58 54h12M82 54h12" stroke="#15171c" stroke-width="5" stroke-linecap="round"/><path d="M64 72h22" stroke="#15171c" stroke-width="5" stroke-linecap="round"/></g>'
            f'<g id="{pid}-mad" opacity="0"><path d="M56 46l14 5M96 46l-14 5" stroke="#15171c" stroke-width="5" stroke-linecap="round"/>'
            '<circle cx="64" cy="57" r="3.5" fill="#15171c"/><circle cx="88" cy="57" r="3.5" fill="#15171c"/>'
            '<path d="M62 76q13-9 26 0" stroke="#15171c" stroke-width="5" fill="none" stroke-linecap="round"/>'
            '<path d="M112 30q6 10 0 14q-6-4 0-14z" fill="#9cc0ff"/></g></svg>')

S = {}

# ------------------------------------------------------------------ 01 HOOK: RM50 bilion (frame 0 = thumbnail)
t_bil = T("bilion"); t_bina = T("bina"); t_ecrl = T("ecrl")
lines = "".join(f'<div class="ln" style="top:{60+i*47%260}px;width:{260+i*53%220}px;left:{i*131%1080}px;height:{4+i%3*3}px;opacity:{.2+i%4*.1:.2f}"></div>' for i in range(12))
S["hook"] = dict(css=r"""
#hk-lines { position:absolute; left:0; top:420px; width:1080px; height:340px; }
#hk-lines .ln { position:absolute; border-radius:6px; background:#5b8cff; }
#hk-rm { top:470px; font:900 300px "Inter"; line-height:1; letter-spacing:-12px; text-shadow:0 0 100px rgba(47,107,255,.6); }
#hk-rm small { font-size:140px; letter-spacing:-4px; vertical-align:110px; margin-right:12px; color:#5b8cff; }
#hk-bil { top:790px; font:900 110px "Inter"; line-height:1; letter-spacing:18px; }
#hk-p { top:960px; }
""", html='<div class="kick">ECRL · ERA BAHARU</div>'
    f'<div id="hk-lines">{lines}</div>'
    '<div class="c" id="hk-rm"><small>RM</small>50</div>'
    '<div class="c" id="hk-bil">BILION</div>'
    '<div class="c" id="hk-p"><span class="pill pb" style="font-size:42px;padding:26px 50px">KOS BINA ECRL</span></div>',
js='tl.fromTo("#hk-lines .ln",{x:0},{x:-1500,duration:%.2f,ease:"none"},0);\n' % DU["hook"]
   + f'tl.fromTo("#hk-rm",{{scale:1}},{{scale:1.08,duration:.14,yoyo:true,repeat:1}},0.2);\n'
   + f'tl.fromTo("#hk-bil",{{scale:1}},{{scale:1.12,duration:.14,yoyo:true,repeat:1}},{L("hook", t_bil):.2f});\n'
   + hide("#hk-p") + pop("#hk-p", L("hook", t_bina), 1.6, .3))

# ------------------------------------------------------------------ 02 WATAK: budak jadi trampolin
t_tramp = T("trampolin"); t_rakam = T("rakam"); t_gelak = T("gelak"); t_up = T("upload"); t_comel = T("comel")
t_penump = T("penumpang sebelah"); t_tarik = T("tarik nafas"); t_istig = T("istighfar")
wd = DU["watak"]
S["watak"] = dict(css=r"""
#wt-win { left:60px; top:400px; width:960px; height:600px; overflow:hidden; }
#wt-sky { position:absolute; left:60px; top:400px; width:960px; height:220px; border-radius:32px 32px 0 0; background:linear-gradient(180deg,rgba(91,140,255,.16),transparent); }
#root .wn { position:absolute; top:430px; width:190px; height:120px; border-radius:18px; border:3px solid rgba(255,255,255,.12); background:rgba(91,140,255,.08); overflow:hidden; }
#root .wn i { position:absolute; top:30px; height:6px; border-radius:4px; background:rgba(255,255,255,.25); }
#wt-kid { left:390px; top:470px; }
#wt-pas { left:810px; top:560px; }
#wt-rec { position:absolute; left:300px; top:430px; width:400px; height:550px; border:6px solid #fff; border-radius:44px; box-shadow:0 0 40px rgba(255,255,255,.25); }
#wt-rec b { position:absolute; left:26px; top:24px; font:900 26px "Inter"; letter-spacing:3px; color:#fff; }
#wt-rec b i { display:inline-block; width:16px; height:16px; border-radius:50%; background:#e5484d; margin-right:10px; vertical-align:1px; }
#root .pr2 { position:absolute; }
#wt-tr { left:0; right:0; top:1040px; text-align:center; }
#root .prt { position:absolute; width:46px; height:22px; border-radius:50%; background:rgba(20,10,10,.55); }
#wt-sw { position:absolute; left:960px; top:560px; font:900 60px "Inter"; color:#e5484d; }
""", html='<div class="kick">DIKONGSI DI MEDIA SOSIAL</div>'
    '<div class="glass" id="wt-win"></div><div id="wt-sky"></div>'
    + "".join(f'<div class="wn" style="left:{110+i*230}px">' + "".join(f'<i class="tree" style="left:{20+k*70}px;width:{40+k*9%30}px;top:{30+k*23%50}px"></i>' for k in range(4)) + '</div>' for i in range(4))
    + seat_html(130, 640, 1.0, "wt-s1") + seat_html(780, 640, 1.0, "wt-s3") + seat_html(395, 700, .95, "wt-s2")
    + "".join(f'<div class="prt" id="wt-p{k}" style="left:{430+k*48}px;top:{720+(k%2)*14}px"></div>' for k in range(3))
    + kid_svg("wt-kid") + passenger_svg("wt-pas")
    + '<div id="wt-rec"><b><i></i>REC</b></div>'
    + '<div class="pr2" id="wt-tr"><span class="pill pr" style="font-size:44px;padding:24px 46px">TRAMPOLIN?!</span></div>'
    + '<div class="pr2" id="wt-gl" style="left:96px;top:1040px"><span class="pill pw" style="font-size:30px">HAHAHA</span></div>'
    + '<div class="pr2" id="wt-up" style="right:96px;top:1040px"><span class="pill pw" style="font-size:30px">UPLOAD ↑</span></div>'
    + '<div class="pr2" id="wt-cm" style="left:96px;top:1150px"><span class="pill pb" style="font-size:30px">MAK AYAH: COMEL</span></div>'
    + '<div class="pr2" id="wt-is" style="right:96px;top:1260px"><span class="pill pr" style="font-size:30px">PENUMPANG: ISTIGHFAR…</span></div>'
    + '<div id="wt-sw">!</div>',
js=rise("#wt-win", 0.02, 60, .4)
   + "".join(f'tl.fromTo(".wn i",{{x:240}},{{x:-260,duration:1.1,repeat:{int(wd/1.1)+1},ease:"none"}},0);\n' for _ in [0])
   + 'tl.set("#wt-kid",{x:0,y:0},0);\n'
   + f'tl.fromTo("#wt-kid-b",{{y:0}},{{y:-80,duration:.2,yoyo:true,repeat:{int(wd/.4)*2-1},ease:"power2.out"}},0.1);\n'
   + f'tl.fromTo("#wt-kid-al",{{rotation:0}},{{rotation:-14,duration:.2,yoyo:true,repeat:{int(wd/.4)*2-1},svgOrigin:"80 104"}},0.1);\n'
   + f'tl.fromTo("#wt-kid-ar",{{rotation:0}},{{rotation:14,duration:.2,yoyo:true,repeat:{int(wd/.4)*2-1},svgOrigin:"140 104"}},0.1);\n'
   + f'tl.fromTo("#wt-s2",{{scaleY:1}},{{scaleY:.94,duration:.2,yoyo:true,repeat:{int(wd/.4)*2-1},transformOrigin:"50% 100%"}},0.3);\n'
   + "".join(hide(f"#wt-p{k}") + pop(f"#wt-p{k}", .5 + k * .8, 1.6, .2) for k in range(3))
   + hide("#wt-tr") + stamp("#wt-tr", L("watak", t_tramp), -4)
   + f'tl.to("#wt-tr",{{opacity:0,duration:.2}},{L("watak", t_rakam) - .1:.2f});\n'
   + hide("#wt-rec") + pop("#wt-rec", L("watak", t_rakam), 1.15, .3)
   + 'tl.fromTo("#wt-rec b i",{opacity:1},{opacity:.15,duration:.3,yoyo:true,repeat:15},%.2f);\n' % L("watak", t_rakam)
   + hide("#wt-gl") + pop("#wt-gl", L("watak", t_gelak), 1.5, .28)
   + hide("#wt-up") + pop("#wt-up", L("watak", t_up), 1.5, .28)
   + f'tl.to("#wt-rec",{{opacity:0,duration:.25}},{L("watak", t_comel) - .1:.2f});\n'
   + f'tl.to("#wt-gl, #wt-up",{{opacity:0,duration:.2}},{L("watak", t_comel) - .1:.2f});\n'
   + hide("#wt-cm") + pop("#wt-cm", L("watak", t_comel), 1.5, .3)
   + f'tl.to("#wt-pas",{{scale:1.12,duration:.3,transformOrigin:"50% 100%",ease:"back.out(2)"}},{L("watak", t_penump):.2f});\n'
   + f'tl.set("#wt-pas-calm",{{opacity:0}},{L("watak", t_tarik):.2f});\n' + f'tl.set("#wt-pas-mad",{{opacity:1}},{L("watak", t_tarik):.2f});\n'
   + f'tl.fromTo("#wt-pas",{{scaleY:1.12}},{{scaleY:1.2,duration:.5,yoyo:true,repeat:1,ease:"sine.inOut"}},{L("watak", t_tarik) + .1:.2f});\n'
   + hide("#wt-is") + stamp("#wt-is", L("watak", t_istig), 3)
   + hide("#wt-sw") + pop("#wt-sw", L("watak", t_istig) + .2, 1.8, .25))

# ------------------------------------------------------------------ 03 TIKTOK → 10
t_tik = T("tiktok"); t_10 = T("sepuluh benda"); t_jangan = T("jangan buat")
tiles = ""
for i in range(10):
    cx, cy = 115 + (i % 5) * 178, 640 + (i // 5) * 210
    tiles += (f'<div id="tk-t{i}" style="position:absolute;left:{cx}px;top:{cy}px;width:160px;height:180px">'
              f'<div class="glass" style="left:0;top:0;width:160px;height:180px;border-radius:24px"></div>'
              + icon(i + 1, 25, 18, 110, "rgba(255,255,255,.7)")
              + f'<div style="position:absolute;left:0;top:136px;width:160px;text-align:center;font:900 26px Inter;color:{DIM}">#{i+1:02d}</div></div>')
S["tiktok"] = dict(css=r"""
#tk-ph { position:absolute; left:330px; top:400px; width:420px; height:760px; border:8px solid #eef0ff; border-radius:56px; background:rgba(14,18,32,.85); box-shadow:0 0 60px rgba(91,140,255,.3); overflow:hidden; }
#tk-ph .rec { position:absolute; left:28px; top:34px; font:900 24px "Inter"; letter-spacing:3px; }
#tk-ph .rec i { display:inline-block; width:16px; height:16px; border-radius:50%; background:#e5484d; margin-right:10px; }
#tk-kau { position:absolute; left:118px; top:170px; }
#tk-kp { position:absolute; left:0; right:0; top:470px; text-align:center; }
#tk-v { position:absolute; left:0; right:0; top:560px; text-align:center; font:900 64px "Inter"; letter-spacing:-1px; }
#tk-vl { position:absolute; left:0; right:0; top:640px; text-align:center; font:900 22px "Inter"; letter-spacing:5px; color:#8a93ad; }
#tk-10 { top:390px; font:900 200px "Inter"; line-height:1; letter-spacing:-6px; }
#tk-k2 { top:600px; }
""", html='<div class="kick" id="tk-k1">SEBELUM KAU PULAK YANG VIRAL…</div>'
    '<div id="tk-a"><div id="tk-ph"><div class="rec"><i></i>REC</div>'
    + passenger_svg("tk-kau").replace('width="170" height="250"', 'width="170" height="250"')
    + '<div id="tk-kp"><span class="pill pr" style="font-size:30px">KAU</span></div>'
    '<div id="tk-v">0</div><div id="tk-vl">TONTONAN</div></div></div>'
    '<div id="tk-b"><div class="c" id="tk-10">0</div>' + tiles + '</div>',
js=rise("#tk-ph", 0.02, 80, .45)
   + f'tl.set("#tk-kau-calm",{{opacity:0}},0);tl.set("#tk-kau-mad",{{opacity:1}},0);\n'
   + hide("#tk-kp") + pop("#tk-kp", L("tiktok", T("kau pulak")), 1.6, .3)
   + count_js("#tk-v", 0, 1.2, L("tiktok", t_tik) - .2, 1.0, '(v<1? Math.round(v*1000)+"K" : v.toFixed(1)+"J")')
   + 'tl.fromTo(".rec i",{opacity:1},{opacity:.15,duration:.3,yoyo:true,repeat:7},0);\n'
   + f'tl.to("#tk-a, #tk-k1",{{opacity:0,y:-60,duration:.25}},{L("tiktok", t_10) - .25:.2f});\n'
   + hide("#tk-b") + f'tl.set("#tk-b",{{opacity:1}},{L("tiktok", t_10) - .2:.2f});\n'
   + count_js("#tk-10", 0, 10, L("tiktok", t_10) - .2, .5, "Math.round(v)", "none")
   + "".join(hide(f"#tk-t{i}") + pop(f"#tk-t{i}", L("tiktok", t_10) - .1 + i * .09, 1.4, .26) for i in range(10))
   + "".join(f'tl.to("#tk-t{i}",{{y:-10,duration:.15,yoyo:true,repeat:1}},{L("tiktok", t_jangan) + i * .05:.2f});\n' for i in range(10)))

# ------------------------------------------------------------------ 04–13 the ten items (one template)
TITLE = {1: "Pusing kerusi<br>sesuka hati", 2: "Tak ikut<br>nombor tiket", 3: "Anak lompat<br>atas kerusi",
         4: "Tumpah air,<br>tak lap", 5: "Calit tahi hidung<br>kat kerusi", 6: "Sembang<br>kuat-kuat",
         7: "Ulang-alik<br>halang laluan", 8: "Tinggal sisa<br>makanan", 9: "Drama tanpa<br>fon telinga",
         10: "Kaki atas<br>kerusi"}
PUNCH = {1: ("KAU BUKAN BOS", "bukan bos"), 2: ("MACAM MINTA HUTANG", "macam minta"), 3: ("BUKAN TAMAN PERMAINAN", "bukan taman"),
         4: ("KEJUTAN BASAH", "kejutan"), 5: ("TISU DAH LAMA WUJUD", "tisu"), 6: ("HAL MAK MERTUA? SIMPAN", "mak mertua"),
         7: ("BUKAN MELAWAT WAD", "waktu melawat"), 8: ("BUKAN KENDURI KAHWIN", "kenduri"), 9: ("KAMI TAK NAK TAHU", "kami tak"),
         10: ("TEMPAT PUNGGUNG ORANG", "punggung")}
X_AT = {1: "sesuka", 2: "tiket", 3: "siap pakai", 4: "lap", 5: "hidung", 6: "kuat", 7: "lalu", 8: "lantai", 9: "telinga", 10: "kerusi"}
MOVE = {1: ("rotation", 14, .9), 2: ("x", 14, .5), 3: ("y", 26, .4), 4: ("rotation", 8, .8), 5: ("x", 18, .45),
        6: ("scale", .05, .35), 7: ("x", 40, 1.4), 8: ("y", 10, .6), 9: ("scale", .05, .4), 10: ("rotation", 6, .7)}
GAG = {  # small extra per item: (html, js-builder)
    6: '<div id="i6-g" style="position:absolute;left:640px;top:820px"><span class="pill pw" style="font-size:24px;padding:14px 22px">"…mak mertua aku tu…"</span></div>',
    9: '<div id="i9-g" style="position:absolute;left:600px;top:820px"><span class="pill pw" style="font-size:24px;padding:14px 22px">"KAU CURANG?!"</span></div>',
    4: '<div id="i4-g" style="position:absolute;left:420px;top:900px;width:260px;height:34px;border-radius:50%;background:rgba(91,140,255,.45);box-shadow:0 0 30px rgba(91,140,255,.6)"></div>',
    8: "".join(f'<div class="i8-g" style="position:absolute;left:{260+k*110}px;top:{915+(k%2)*18}px;width:{26+k*7%18}px;height:{18+k*5%10}px;border-radius:6px;background:rgba(255,255,255,.55);transform:rotate({k*37%60-30}deg)"></div>' for k in range(6)),
}
def progress_html(n):
    out = ""
    for i in range(1, 11):
        x = 540 - 9 * 38 + (i - 1) * 76
        if i < n: st, d = f"background:{RED};opacity:.75", 22
        elif i == n: st, d = f"background:{RED};box-shadow:0 0 0 5px #fff,0 0 24px {RED}", 34
        else: st, d = "background:rgba(255,255,255,.14)", 22
        out += f'<div id="pg{n}-{i}" style="position:absolute;left:{x-d/2:.0f}px;top:{1300-d/2:.0f}px;width:{d}px;height:{d}px;border-radius:50%;{st}"></div>'
    return out
for n in range(1, 11):
    sid = f"i{n}"; t0 = ST[sid]; du = DU[sid]
    num = T(NUMW[n - 1], after=t0)
    tx = T(X_AT[n], after=num, end=True); tp = T(PUNCH[n][1], after=num)
    prop, amt, per = MOVE[n]
    gag = GAG.get(n, "")
    js = (rise(f"#{sid}-card", .02, 50, .35) + hide(f"#{sid}-k") + pop(f"#{sid}-k", .05, 1.3, .25)
          + f'tl.set("#{sid}-ic .dr",{{strokeDashoffset:1}},0);tl.to("#{sid}-ic .dr",{{strokeDashoffset:0,duration:.55,stagger:.06,ease:"power2.out"}},.12);\n'
          + hide(f"#{sid}-t") + rise(f"#{sid}-t", L(sid, num) + .25, 30, .35)
          + hide(f"#{sid}-x") + stamp(f"#{sid}-x", L(sid, tx) - .05, 0)
          + f'tl.to("#{sid}-card",{{x:-14,duration:.05,yoyo:true,repeat:3}},{L(sid, tx) + .17:.2f});\n'
          + hide(f"#{sid}-p") + pop(f"#{sid}-p", L(sid, tp), 1.5, .3)
          + wobble(f"#{sid}-mv", .7, du - .9, prop, amt, per)
          + hide(f"#pg{n}-{n}") + pop(f"#pg{n}-{n}", .3, 2, .3))
    if n in (6, 9): js += hide(f"#{sid}-g") + pop(f"#{sid}-g", L(sid, tp) + .35, 1.5, .28)
    if n == 4: js += f'tl.fromTo("#i4-g",{{opacity:0,scaleX:.2}},{{opacity:1,scaleX:1,duration:.5,ease:"power2.out"}},{L(sid, num) + .5:.2f});\n'
    if n == 8: js += hide(".i8-g") + f'tl.fromTo(".i8-g",{{opacity:0,y:-120}},{{opacity:1,y:0,duration:.35,stagger:.07,ease:"bounce.out"}},{L(sid, num) + .6:.2f});\n'
    S[sid] = dict(css=f"#{sid}-mv {{ position:absolute; left:330px; top:450px; width:420px; height:420px; transform-origin:50% 60%; }}",
        html=(f'<div class="kick" id="{sid}-k">JANGAN · #{n:02d}</div>'
              f'<div class="glass" id="{sid}-card" style="left:190px;top:400px;width:700px;height:560px"></div>'
              f'<div id="{sid}-mv">' + icon(n, 0, 0, 420, iid=f"{sid}-ic", draw=True) + '</div>' + gag
              + f'<div class="xb" id="{sid}-x" style="left:780px;top:370px;width:120px;height:120px;font-size:68px;line-height:120px">✕</div>'
              f'<div class="h" id="{sid}-t" style="top:1000px;font-size:{68 if len(TITLE[n]) > 26 else 76}px">{TITLE[n]}</div>'
              f'<div class="c" id="{sid}-p" style="top:1180px"><span class="pill pb" style="font-size:34px">{PUNCH[n][0]}</span></div>'
              + progress_html(n)),
        js=js)
# title is two lines now: move the pill + dots down a little
for n in range(1, 11):
    S[f"i{n}"]["html"] = S[f"i{n}"]["html"].replace('style="top:1180px"', 'style="top:1190px"')

# ------------------------------------------------------------------ 14 AJAR: ✕ → ✓
t_teruja = T("teruja"); t_dewasa = T("yang dewasa"); t_ajar = T("ajar"); t_tunggu = T("jangan tunggu"); t_rajuk = T("merajuk")
tiles2 = ""
for i in range(10):
    cx, cy = 115 + (i % 5) * 178, 420 + (i // 5) * 210
    tiles2 += (f'<div id="aj-t{i}" style="position:absolute;left:{cx}px;top:{cy}px;width:160px;height:180px">'
               f'<div class="glass aj-g" id="aj-g{i}" style="left:0;top:0;width:160px;height:180px;border-radius:24px;border-color:rgba(229,72,77,.5)"></div>'
               + icon(i + 1, 25, 30, 110)
               + f'<div class="xb" id="aj-x{i}" style="left:112px;top:-18px;width:60px;height:60px;font-size:32px;line-height:60px">✕</div>'
               f'<div class="tk" id="aj-k{i}" style="left:112px;top:-18px;width:60px;height:60px;font-size:34px;line-height:60px">✓</div></div>')
S["ajar"] = dict(css=r"""
#aj-h { top:880px; }
#aj-p1 { top:1130px; } #aj-p2 { top:1235px; }
""", html='<div class="kick">BUDAK TERUJA? BIASA LA TU</div>' + tiles2
    + '<div class="h" id="aj-h">Tapi yang dewasa<br><span style="color:#5b8cff">kena ajar.</span></div>'
    + '<div class="c" id="aj-p1"><span class="pill pw" style="font-size:30px">JANGAN TUNGGU ORANG TEGUR</span></div>'
    + '<div class="c" id="aj-p2"><span class="pill pr" style="font-size:30px">LEPAS TU KITA PULAK MERAJUK</span></div>',
js="".join(hide(f"#aj-t{i}") + pop(f"#aj-t{i}", .05 + i * .06, 1.3, .25) + hide(f"#aj-k{i}") for i in range(10))
   + hide("#aj-h") + rise("#aj-h", L("ajar", t_dewasa) - .1, 40, .4)
   + "".join(f'tl.to("#aj-x{i}",{{opacity:0,scale:.3,duration:.15}},{L("ajar", t_ajar) + i * .1:.2f});\n'
             + pop(f"#aj-k{i}", L("ajar", t_ajar) + i * .1 + .05, 1.8, .25)
             + f'tl.to("#aj-g{i}",{{borderColor:"rgba(91,140,255,.7)",duration:.2}},{L("ajar", t_ajar) + i * .1:.2f});\n' for i in range(10))
   + hide("#aj-p1") + pop("#aj-p1", L("ajar", t_tunggu), 1.5, .3)
   + hide("#aj-p2") + stamp("#aj-p2", L("ajar", t_rajuk), -3))

# ------------------------------------------------------------------ 15 AKHIR: adab pun biar setaraf + share
t_dunia = T("bertaraf dunia"); t_adab = T("adab pun"); t_setaraf = T("setaraf"); t_hantar = T("hantar"); t_cuti = T("cuti")
S["akhir"] = dict(css=r"""
#ak-h1 { top:400px; font-size:56px; color:#8a93ad; letter-spacing:-1px; }
#ak-h2 { top:500px; font-size:112px; line-height:1; }
#ak-st { position:relative; display:inline-block; color:#fff; isolation:isolate; }
#ak-sw { position:absolute; left:-10px; right:-10px; bottom:-6px; height:18px; background:#2f6bff; z-index:-1; border-radius:6px; transform-origin:0 50%; }
#ak-chat { left:110px; top:780px; width:860px; height:420px; }
#root .bub { position:absolute; max-width:600px; padding:22px 30px; font:700 34px "Inter"; line-height:1.25; }
#ak-m1 { left:150px; top:860px; border-radius:28px 28px 28px 8px; background:rgba(255,255,255,.1); }
#ak-m2 { right:150px; top:1000px; border-radius:28px 28px 8px 28px; background:#2f6bff; }
#ak-end { top:1250px; }
""", html='<div class="kick">TREN DAH BERTARAF DUNIA</div>'
    '<div class="h" id="ak-h2">ADAB PUN<br>BIAR <span id="ak-st"><span id="ak-sw"></span>SETARAF</span></div>'
    '<div class="glass" id="ak-chat"></div>'
    f'<div id="ak-cl" style="position:absolute;left:150px;top:812px;font:900 26px Inter;letter-spacing:4px;color:{DIM}">GROUP FAMILY · 8 AHLI</div>'
    '<div class="bub" id="ak-m1">Cuti ni jom bawa budak-budak naik ECRL!</div>'
    '<div class="bub" id="ak-m2">Jom. Tapi tengok video ni dulu ↓</div>'
    f'<div id="ak-rd" style="position:absolute;right:150px;top:1130px;font:700 24px Inter;color:{DIM}">✓✓ dibaca</div>'
    '<div class="c" id="ak-end"><span class="pill pw" style="font-size:36px">HANTAR KAT GROUP FAMILY ↓</span></div>',
js=hide("#ak-h2") + rise("#ak-h2", L("akhir", t_adab) - .1, 50, .45)
   + f'tl.fromTo("#ak-sw",{{scaleX:0}},{{scaleX:1,duration:.4,ease:"power2.out"}},{L("akhir", t_setaraf):.2f});\n'
   + f'tl.fromTo("#ak-st",{{scale:1}},{{scale:1.1,duration:.15,yoyo:true,repeat:1}},{L("akhir", t_setaraf):.2f});\n'
   + hide("#ak-chat") + hide("#ak-cl") + rise("#ak-chat", L("akhir", t_hantar) - .3, 60, .4) + rise("#ak-cl", L("akhir", t_hantar) - .2, 20, .3)
   + hide("#ak-m1") + pop("#ak-m1", L("akhir", t_hantar) + .1, 1.2, .3)
   + hide("#ak-m2") + rise("#ak-m2", L("akhir", t_cuti) - .1, 40, .35)
   + hide("#ak-rd") + f'tl.fromTo("#ak-rd",{{opacity:0}},{{opacity:1,duration:.2}},{L("akhir", t_cuti) + .6:.2f});\n'
   + hide("#ak-end") + pop("#ak-end", L("akhir", VO_LEN) + .1, 1.5, .35)
   + f'tl.fromTo("#ak-end",{{scale:1}},{{scale:1.06,duration:.45,yoyo:true,repeat:1,ease:"sine.inOut"}},{L("akhir", VO_LEN) + .6:.2f});\n')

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
DISPLAY = {0: "RM50", 1: "", 3: "ringgit…"}   # "Lima puluh bilion ringgit…" -> "RM50 bilion ringgit…"
W_ = []
for i, w in enumerate(RAW):
    t = DISPLAY.get(i, w["text"])
    if t == "" and W_: W_[-1]["end"] = w["end"]; continue
    if norm(w["text"]) == "sepuluh" and i + 1 < len(RAW) and norm(RAW[i + 1]["text"]) == "benda": t = "10"
    W_.append(dict(text=t, start=w["start"], end=w["end"]))
KEY_RED = {"trampolin.", "istighfar", "TikTok", "jangan", "Jangan", "sesuka", "tahi", "hidung", "kuat-kuat.", "merajuk.", "curang"}
KEY_BLUE = {"RM50", "bilion", "ECRL.", "bos,", "pejabat.", "hutang.", "permainan.", "kejutan", "basah", "tisu", "mertua.",
            "wad.", "kahwin.", "siapa.", "punggung", "ajar.", "setaraf.", "dunia.", "family,", "10", "Satu.", "Dua.", "Tiga.", "Empat.",
            "Lima.", "Enam.", "Tujuh.", "Lapan.", "Sembilan.", "Sepuluh."}
def color(w):
    t = w["text"]
    if t in ("Jangan", "jangan") and w["start"] > 20: return None
    return RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("tahi", "hidung"), ("mak", "mertua."), ("fon", "telinga."), ("tak", "boleh"), ("tak", "nak"), ("orang", "lain"), ("taman", "permainan.")}
def split_bal(ws):
    if ln(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(ln(ws[:k]), ln(ws[k:])) + (40 if (ws[k-1]["text"], ws[k]["text"]) in NOBREAK else 0) + (8 if ws[k-1]["text"].lower() in ("di", "ke", "dan", "yang", "kat", "untuk", "dengan", "macam", "tak", "atas") else 0))
    return split_bal(ws[:best]) + split_bal(ws[best:])
sents, cur = [], []
for j, w in enumerate(W_):
    cur.append(w); nxt = W_[j+1] if j + 1 < len(W_) else None
    if nxt is None or re.search(r"[.?!…]$", w["text"]) or nxt["start"] - w["end"] > 0.35:
        sents.append(cur); cur = []
# item numbers ("Satu.") ride with the next sentence
merged = []
for snt in sents:
    if merged and len(merged[-1]) == 1 and norm(merged[-1][0]["text"]) in NUMW and ln(merged[-1] + snt) <= MAXC:
        merged[-1] = merged[-1] + snt
    else: merged.append(snt)
groups = []
for snt in merged:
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
RED_ON = [(t_tramp, .45), (C_TIKTOK, .2), (C_ITEM[0], .55), (C_AJAR, .3), (t_ajar, 0), (t_rajuk, .4), (C_END, 0)]
red_js = "".join(f'tl.to("#b-red",{{opacity:{a_},duration:.4}},{t:.2f});\n' for t, a_ in RED_ON)
clk = '<div class="clk cb" id="clk-0"><i></i>10 ADAB TREN</div>' + "".join(f'<div class="clk cr" id="clk-{n}"><i></i>JANGAN {n}/10</div>' for n in range(1, 11)) \
      + '<div class="clk cb" id="clk-ok"><i></i>10/10 ✓</div>'
clk_js = 'tl.set("#clk-0",{opacity:1},0);\n' + "".join(f'tl.set("#clk-{n}",{{opacity:0}},0);\n' for n in range(1, 11)) + 'tl.set("#clk-ok",{opacity:0},0);\n'
prev = "#clk-0"
for n in range(1, 11):
    t = C_ITEM[n - 1] + .1
    clk_js += f'tl.set("{prev}",{{opacity:0}},{t:.2f});\ntl.fromTo("#clk-{n}",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{t:.2f});\n'
    prev = f"#clk-{n}"
clk_js += f'tl.set("{prev}",{{opacity:0}},{t_ajar:.2f});\ntl.fromTo("#clk-ok",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{t_ajar:.2f});\n'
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
.cb {{ background:rgba(47,107,255,.16); border:2px solid rgba(91,140,255,.65); }} .cb i {{ background:#5b8cff; }}
.cr {{ background:rgba(229,72,77,.18); border:2px solid rgba(229,72,77,.75); }} .cr i {{ background:#e5484d; }}
#captions-host {{ z-index:15; display:var(--caps, block); }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bg" data-layout-ignore></div>
  <div id="grid" data-layout-ignore></div>
  <div class="blob" id="b-blue" data-layout-ignore></div>
  <div class="blob" id="b-red" data-layout-ignore></div>
  <div id="topbar"><i></i>ECRL · ADAB TREN</div>
  {clk}
{hosts}
  <div id="captions-host" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <div id="vig" data-layout-ignore></div>
  <audio id="vo" class="clip" src="assets/voiceover.mp3" data-start="0" data-duration="{VO_LEN:.2f}" data-track-index="4" data-volume="1"></audio>
  <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.5"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#b-blue",{{x:0,y:0}},{{x:260,y:-120,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
tl.fromTo("#b-red",{{x:0,y:0}},{{x:-220,y:160,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
{red_js}{clk_js}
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
beats = {k: v for k, v in globals().items() if k.startswith(("t_", "C_")) and isinstance(v, (int, float)) and not isinstance(v, bool)}
beats["items"] = [dict(num=T(NUMW[n - 1], after=ST[f"i{n}"]), x=T(X_AT[n], after=ST[f"i{n}"], end=True), p=T(PUNCH[n][1], after=ST[f"i{n}"])) for n in range(1, 11)]
json.dump({"scenes": SCENES, "beats": beats, "total": TOTAL}, open(os.path.join(ROOT, "assets", "beats.json"), "w"), indent=1)
print("TOTAL", TOTAL); print(SCENES); print("groups:", len(groups)); print(" | ".join(gtxt(g) for g in groups))
