#!/usr/bin/env python3
"""Build index.html + compositions/*.html for sindiket-tudm-video ("Jangan Panggil Sindiket TUDM"), MERAH BIRU look.
Builder pattern from siasatan-video/tools/build.py. Beat times come from the transcript with T("phrase").
The recorded VO stops at "masih diburu": the A/B question is a silent end card (END_CARD seconds).
"""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                               os.path.join(ROOT, "assets", "voiceover.mp3")], capture_output=True, text=True).stdout)
END_CARD = 4.2
TOTAL = round(VO_LEN + END_CARD, 2)

# ------------------------------------------------------------------ transcript + word lookup
words = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
words = words.get("words", words) if isinstance(words, dict) else words
RAW0 = [dict(text=w["text"].strip(), start=w["start"], end=w["end"]) for w in words if w["text"].strip()]
MERGE = {("juru", "terbang"): "juruterbang", ("juta", "ringgit"): "juta"}
FIX = {"syndikat": "sindiket", "Shabu": "syabu,", "TUDT": "TUDM", "asset": "aset", "156": "RM156", "besar,": "besar."}
RAW, i = [], 0
while i < len(RAW0):
    w = RAW0[i]; nx = RAW0[i + 1] if i + 1 < len(RAW0) else None
    key = (w["text"].lower().strip(",.?"), re.sub(r"[,.?!]", "", nx["text"].lower())) if nx else None
    if key in MERGE:
        tail = re.sub(r"^[^,.?!]*", "", nx["text"])
        RAW.append(dict(text=MERGE[key] + tail, start=w["start"], end=nx["end"])); i += 2; continue
    t = w["text"]
    for a, b in FIX.items(): t = t.replace(a, b)
    if re.fullmatch(r"mas[.,]?", t): t = t.upper()
    RAW.append(dict(text=t, start=w["start"], end=w["end"])); i += 1
for k, w in enumerate(RAW):
    p = RAW[k-1]["text"].lower() if k else ""
    if w["text"] == "itu" and p == "nama": w["text"] = "tu"
    if w["text"] == "ini" and p == "kes": w["text"] = "ni"
    if w["text"] == "dadah" and p == "kes": w["text"] = "dadah,"
    if w["text"] == "dalam" and p == "menteri": w["text"] = "Dalam"
    if w["text"] == "negeri": w["text"] = "Negeri"
    if k and w["text"] == "dipercayai" and RAW[k-1]["text"].endswith("."): w["text"] = "Dipercayai"
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
TOK = [norm(w["text"]) for w in RAW]
def T(phrase, after=0.0, end=False):
    ps = [norm(p) for p in phrase.split()]
    for i in range(len(TOK) - len(ps) + 1):
        if RAW[i]["start"] + 1e-6 < after: continue
        if all(TOK[i + k].startswith(p) for k, p in enumerate(ps)):
            return RAW[i + len(ps) - 1]["end"] if end else RAW[i]["start"]
    raise SystemExit(f"phrase not found: {phrase!r} after {after}")

C_ANGKA = T("kenapa") - 0.1
C_PETA = T("menteri dalam") - 0.1
C_TAHAN = T("29") - 0.1
C_HUJAH = T("tapi kata") - 0.1
C_MAS = T("dia banding") - 0.1
C_ISTILAH = T("dia minta") - 0.1
C_SOAL = T("tapi soalan") - 0.1
C_PILIH = VO_LEN + 0.05
CUTS = [0.0, C_ANGKA, C_PETA, C_TAHAN, C_HUJAH, C_MAS, C_ISTILAH, C_SOAL, C_PILIH, TOTAL]
IDS = ["hook", "angka", "peta", "tahan", "hujah", "mas", "istilah", "soal", "pilih"]
SCENES = [(i, round(CUTS[k], 3), round(CUTS[k + 1] - CUTS[k], 3)) for k, i in enumerate(IDS)]
ST = {sid: st for sid, st, _ in SCENES}
def L(sid, t): return round(max(0.02, t - ST[sid]), 3)

BLUE, BLUE2, RED, INK, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"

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
#root .note { position:absolute; left:0; right:0; text-align:center; font:700 26px "Inter"; color:#5b6582; letter-spacing:1px; }
#root .por { position:absolute; border-radius:50%; overflow:hidden; background:#1d2948; }
#root .por img { width:100%; height:100%; object-fit:cover; filter:grayscale(1) contrast(1.08) brightness(1.05); }
#root .tag { position:absolute; width:48px; height:48px; border-radius:50%; background:#2f6bff; box-shadow:0 0 0 4px #fff,0 0 24px #2f6bff; font:900 24px "Inter"; line-height:48px; text-align:center; }
"""

def portrait(pid, name, x, y, size, ring=BLUE, glow=True):
    sh = f"box-shadow:0 0 0 {max(5, size // 40)}px {ring}" + (f",0 0 {size // 3}px {ring}88" if glow else "")
    return (f'<div class="por" id="{pid}" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;{sh}">'
            f'<img src="../assets/photos/{name}-sq.jpg"></div>')

def count_js(sel, a, b, t, d, fmt, ease="power2.out"):
    return (f'{{const el=document.querySelector("{sel}");const o={{v:{a}}};'
            f'tl.fromTo(o,{{v:{a}}},{{v:{b},duration:{d},ease:"{ease}",onUpdate:()=>{{const v=o.v;el.textContent={fmt};}}}},{t});}}\n')
def pop(sel, t, s=1.35, d=.32):
    return f'tl.fromTo("{sel}",{{opacity:0,scale:{s}}},{{opacity:1,scale:1,duration:{d},ease:"back.out(2.2)"}},{t});\n'
def rise(sel, t, y=60, d=.45):
    return f'tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"power3.out"}},{t});\n'
def hide(sel): return f'tl.set("{sel}",{{opacity:0}},0);'

S = {}

def slam(sel, t, rot=-6):
    return hide(sel) + f'tl.fromTo("{sel}",{{opacity:0,scale:2,rotation:{rot}}},{{opacity:1,scale:1,rotation:0,duration:.22,ease:"power4.in"}},{t:.3f});\n'
def pin(sel, t):
    return hide(sel) + f'tl.fromTo("{sel}",{{opacity:0,scale:2,transformOrigin:"50% 50%"}},{{opacity:1,scale:1,transformOrigin:"50% 50%",duration:.32,ease:"back.out(2.2)"}},{t:.3f});\n'
def slide(sel, t):
    return hide(sel) + f'tl.fromTo("{sel}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.38,ease:"power3.out"}},{t:.3f});\n'
def strike(sel, t, d=.28):
    return f'tl.fromTo("{sel}",{{scaleX:0}},{{scaleX:1,duration:{d},ease:"power3.inOut"}},{t:.3f});\n'
PLANE = lambda col, w: (f'<svg width="{w}" height="{w}" viewBox="0 0 24 24" fill="{col}"><path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/></svg>')
ROW_CSS = r"""
#root .row { position:absolute; left:90px; width:900px; height:170px; }
#root .row .glass { inset:0; }
#root .row .ic { position:absolute; left:36px; top:0; width:92px; height:170px; display:flex; align-items:center; justify-content:center; font:900 84px "Inter"; line-height:1; }
#root .row .tx { position:absolute; left:156px; top:0; height:170px; display:flex; align-items:center; font:900 42px "Inter"; line-height:1.18; }
#root .row .st { position:absolute; right:34px; top:0; height:170px; display:flex; align-items:center; }
#root .row .pill { font-size:28px; padding:20px 30px; }
"""
def row(rid, y, ic, tx, kls, st, extra=""):
    return (f'<div class="row" id="{rid}" style="top:{y}px"><div class="glass" style="{extra}"></div><div class="ic">{ic}</div>'
            f'<div class="tx"><span>{tx}</span></div><div class="st"><span class="pill {kls}" id="{rid}-s">{st}</span></div></div>')

# ------------------------------------------------------------------ 01 HOOK (frame 0 = thumbnail)
t_sin = T("sindiket"); t_minta = T("permintaan"); t_kha = T("khaled"); t_hari = T("hari terakhir")
S["hook"] = dict(css=r"""
#hk-t { top:930px; font:900 104px "Inter"; line-height:1; letter-spacing:-4px; }
#hk-l { position:absolute; left:80px; top:978px; width:920px; height:16px; border-radius:8px; background:#e5484d; transform-origin:0 50%; box-shadow:0 0 30px rgba(229,72,77,.7); }
#hk-p1 { top:1085px; } #hk-n { top:810px; } #hk-p2 { top:1195px; }
""", html='<div class="kick">MENTERI PERTAHANAN · 23 DIS 2026</div>' + portrait("hk-por", "khaled", 315, 390, 450)
    + '<div class="c" id="hk-t">“SINDIKET TUDM”</div><div id="hk-l"></div>'
    + '<div class="c" id="hk-n"><span class="pill pw" style="font-size:34px;padding:18px 34px">KHALED NORDIN</span></div>'
    + '<div class="c" id="hk-p1"><span class="pill pr" style="font-size:36px;padding:22px 42px">JANGAN PANGGIL MACAM TU</span></div>'
    + '<div class="c" id="hk-p2"><span class="pill pb">HARI TERAKHIR SEBAGAI MENTERI</span></div>',
js='tl.to("#hk-por",{scale:1.04,duration:4,ease:"none"},0);\n' + strike("#hk-l", L("hook", t_sin) + .35)
   + f'tl.to("#hk-t",{{color:"{DIM}",duration:.3}},{L("hook", t_sin) + .5});\n'
   + f'tl.fromTo("#hk-p1",{{scale:1}},{{scale:1.08,duration:.14,yoyo:true,repeat:1}},{L("hook", T("panggil"))});\n'
   + hide("#hk-n") + pop("#hk-n", L("hook", t_kha), 1.6, .3) + hide("#hk-p2") + pop("#hk-p2", L("hook", t_hari), 1.6, .3))

# ------------------------------------------------------------------ 02 ANGKA
t_lekat = T("melekat"); t_besar = T("besar"); t_dip = T("dipercayai"); t_tan = T("tan"); t_rm = T("rm156")
bricks = "".join(f'<i class="bk" id="ak-b{i}" style="left:{190 + (i % 10) * 71}px;top:{1192 - (i // 10) * 44}px"></i>' for i in range(30))
S["angka"] = dict(css=r"""
#ak-a, #ak-b { position:absolute; inset:0; }
#ak-s { top:560px; } #ak-s span { display:inline-block; font:900 88px "Inter"; line-height:1; letter-spacing:-3px; color:#0a0f1f; background:#fff; border-radius:26px; padding:44px 48px; box-shadow:0 24px 80px rgba(0,0,0,.6); }
#ak-m { top:870px; font:900 92px "Inter"; line-height:1; letter-spacing:-2px; color:#e5484d; }
#ak-n { top:410px; font:900 250px "Inter"; line-height:1; letter-spacing:-9px; color:#e5484d; }
#ak-y { top:680px; font:900 44px "Inter"; line-height:1; letter-spacing:12px; color:#8a93ad; }
#ak-c { position:absolute; left:140px; top:790px; width:800px; height:210px; } #ak-c .glass { inset:0; }
#ak-r { top:55px; font:900 104px "Inter"; line-height:1; letter-spacing:-3px; }
#root .bk { position:absolute; width:62px; height:36px; border-radius:8px; background:#e5484d; box-shadow:inset 0 0 0 3px rgba(255,255,255,.18); }
#ak-u { top:1262px; font:900 28px "Inter"; line-height:1; letter-spacing:3px; color:#8a93ad; }
""", html='<div id="ak-a"><div class="kick">KENAPA NAMA TU MELEKAT?</div><div class="c" id="ak-s"><span>“SINDIKET TUDM”</span></div><div class="c" id="ak-m">KES NI BESAR</div></div>'
    + '<div id="ak-b"><div class="kick">DIPERCAYAI DISELUDUP</div><div class="c" id="ak-n">0 TAN</div><div class="c" id="ak-y">SYABU</div>'
    + '<div id="ak-c"><div class="glass"></div><div class="c" id="ak-r">RM0 JUTA</div></div>' + bricks
    + '<div class="c" id="ak-u">1 BUNGKUSAN = 100 KG</div></div>',
js=hide("#ak-s") + f'tl.fromTo("#ak-s",{{opacity:0,scale:1.9,rotation:10}},{{opacity:1,scale:1,rotation:-5,duration:.26,ease:"power4.in"}},{L("angka", T("nama"))});\n'
   + f'tl.to("#ak-s",{{rotation:-3,duration:.12,yoyo:true,repeat:3}},{L("angka", t_lekat)});\n'
   + slam("#ak-m", L("angka", t_besar) - .1)
   + f'tl.to("#ak-a",{{opacity:0,duration:.14}},{L("angka", t_dip) - .02});\n' + hide("#ak-b")
   + f'tl.to("#ak-b",{{opacity:1,duration:.14}},{L("angka", t_dip) + .08});\n'
   + count_js("#ak-n", 0, 3, L("angka", t_dip) + .2, t_tan - t_dip, '(v>=2.96?"3":v.toFixed(1))+" TAN"', "power1.inOut")
   + "".join(f'tl.fromTo("#ak-b{i}",{{opacity:0,y:-50}},{{opacity:1,y:0,duration:.16,ease:"power2.in"}},{L("angka", t_dip) + .2 + i * (t_tan - t_dip) / 30:.3f});\n' for i in range(30))
   + f'tl.fromTo("#ak-n",{{scale:1}},{{scale:1.08,duration:.13,yoyo:true,repeat:1}},{L("angka", t_tan) + .2});\n'
   + hide("#ak-y") + rise("#ak-y", L("angka", T("syabu")), 20, .25)
   + hide("#ak-c") + rise("#ak-c", L("angka", t_rm) - .12, 60, .35) + count_js("#ak-r", 0, 156, L("angka", t_rm), .7, '"RM"+Math.round(v)+" JUTA"'))

# ------------------------------------------------------------------ 03 PETA (Lembah Klang -> Labuan / Tawau)
GEO = json.load(open(os.path.join(ROOT, "assets", "geo", "map.json")))
t_dua = T("2" if "2" in TOK else "dua", after=C_PETA); t_lab = T("labuan"); t_taw = T("tawau"); t_21 = T("21")
MY = 640
pt = lambda k: (GEO["pts"][k][0], GEO["pts"][k][1])
(sx, sy), (lx, ly), (tx, ty) = pt("klang"), pt("labuan"), pt("tawau")
def arcd(a, b, h): return f"M{a[0]},{a[1]}Q{(a[0]+b[0])/2:.0f},{min(a[1], b[1])-h} {b[0]},{b[1]}"
bars = ""
for i in range(21):
    x = 104 + i * 40 + (32 if i >= 14 else 0)
    bars += f'<i class="br" id="pt-b{i}" style="left:{x}px"></i>'
S["peta"] = dict(css=r"""
#pt-a, #pt-b { font:900 170px "Inter"; line-height:1; letter-spacing:-6px; top:400px; } #pt-a small, #pt-b small { font-size:72px; letter-spacing:-1px; }
#pt-map { position:absolute; left:0; top:%dpx; overflow:visible; }
#root .ml { position:absolute; font:900 30px "Inter"; line-height:1; letter-spacing:2px; white-space:nowrap; }
#root .br { position:absolute; top:1110px; width:30px; height:84px; border-radius:8px; background:#1d2948; }
#pt-l1, #pt-l2 { position:absolute; top:1222px; font:900 30px "Inter"; line-height:1; letter-spacing:1px; color:#8a93ad; text-align:center; }
#pt-l1 b, #pt-l2 b { color:#e5484d; }
""" % MY, html='<div class="kick">MENURUT MENTERI DALAM NEGERI</div>'
    + '<div class="c" id="pt-a">2 <small>PANGKALAN</small></div><div class="c" id="pt-b"><span style="color:#e5484d">21</span> <small>KALI</small></div>'
    + f'<svg id="pt-map" width="1080" height="430" viewBox="0 0 1080 430"><g id="pt-land">'
    + "".join(f'<path d="{s["d"]}" fill="#16224a" stroke="rgba(255,255,255,.2)" stroke-width="1.5" class="{"pt-hot" if s["hot"] else ""}"/>' for s in GEO["shapes"]) + '</g>'
    + f'<path id="pt-r1" d="{arcd((sx, sy), (lx, ly), 190)}" fill="none" stroke="{RED}" stroke-width="7" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/>'
    + f'<path id="pt-r2" d="{arcd((sx, sy), (tx, ty), 300)}" fill="none" stroke="{RED}" stroke-width="7" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1"/>'
    + "".join(f'<g id="pt-d{i}"><circle cx="{x}" cy="{y}" r="27" fill="none" stroke="{c}" stroke-width="4" opacity=".7"/><circle cx="{x}" cy="{y}" r="12" fill="#fff" stroke="{c}" stroke-width="7"/></g>'
              for i, (x, y, c) in enumerate([(sx, sy, BLUE), (lx, ly, RED), (tx, ty, RED)]))
    + '</svg>'
    + f'<div class="ml" id="pt-n0" style="left:84px;top:{MY+sy+110:.0f}px;color:{BLUE2}">LEMBAH KLANG</div>'
    + f'<div class="ml" id="pt-n1" style="right:{1080-lx+40:.0f}px;top:{MY+ly-14:.0f}px">LABUAN</div>'
    + f'<div class="ml" id="pt-n2" style="right:72px;top:{MY+ty+46:.0f}px">TAWAU</div>'
    + bars + '<div id="pt-l1" style="left:104px;width:550px">LABUAN · <b>14</b></div><div id="pt-l2" style="left:696px;width:270px">TAWAU · <b>7</b></div>',
js=rise("#pt-map", 0.05, 50, .45) + pin("#pt-d0", .5) + hide("#pt-n0") + rise("#pt-n0", .6, 16, .3)
   + hide("#pt-a") + pop("#pt-a", L("peta", t_dua), 1.4, .3) + f'tl.to(".pt-hot",{{fill:"#5a1d27",stroke:"{RED}",duration:.3}},{L("peta", t_dua) + .3});\n'
   + f'tl.to("#pt-r1",{{strokeDashoffset:0,duration:.55,ease:"power2.inOut"}},{L("peta", t_lab) - .4});\n'
   + pin("#pt-d1", L("peta", t_lab) + .1) + hide("#pt-n1") + rise("#pt-n1", L("peta", t_lab) + .1, 16, .25)
   + f'tl.to("#pt-r2",{{strokeDashoffset:0,duration:.55,ease:"power2.inOut"}},{L("peta", t_taw) - .4});\n'
   + pin("#pt-d2", L("peta", t_taw) + .1) + hide("#pt-n2") + rise("#pt-n2", L("peta", t_taw) + .1, 16, .25)
   + f'tl.to("#pt-a",{{opacity:0,duration:.1}},{L("peta", t_21) - .1});\n' + hide("#pt-b") + pop("#pt-b", L("peta", t_21), 1.5, .28)
   + 'tl.fromTo(".br",{opacity:0,scaleY:.3},{opacity:1,scaleY:1,duration:.3,stagger:.02},0.7);\n'
   + "".join(f'tl.to("#pt-b{i}",{{backgroundColor:"{RED}",duration:.06}},{L("peta", t_21) + i * .03:.3f});\n' for i in range(21))
   + hide("#pt-l1") + rise("#pt-l1", L("peta", t_lab) + .2, 16, .25) + hide("#pt-l2") + rise("#pt-l2", L("peta", t_taw) + .2, 16, .25))

# ------------------------------------------------------------------ 04 TAHAN 9 / 29
t_29 = T("29"); t_9 = T("9"); t_war = T("warga")
ppl = ""
for i in range(29):
    r, c_ = divmod(i, 8); n = 8 if r < 3 else 5
    x = 540 - (n * 104 - 28) / 2 + c_ * 104
    ppl += (f'<svg class="pp" id="th-p{i}" style="left:{x:.0f}px;top:{650+r*116}px" width="76" height="92" viewBox="0 0 76 92"><g fill="#33406b" id="th-g{i}">'
            '<circle cx="38" cy="22" r="19"/><path d="M4 92V74a28 28 0 0 1 28-28h12a28 28 0 0 1 28 28v18z"/></g></svg>')
S["tahan"] = dict(css=r"""
#root .pp { position:absolute; }
#th-n { top:400px; font:900 210px "Inter"; line-height:1; letter-spacing:-7px; } #th-d { font-size:84px; letter-spacing:-1px; color:#8a93ad; }
#th-p { top:1150px; }
""", html='<div class="kick">DITAHAN SETAKAT 22 DIS</div><div class="c" id="th-n"><span id="th-9">0</span><span id="th-d"></span></div>' + ppl
    + '<div class="c" id="th-p"><span class="pill pr">9 PEGAWAI &amp; ANGGOTA TUDM</span></div>',
js=count_js("#th-9", 0, 29, L("tahan", t_29), .5, "Math.round(v)")
   + "".join(f'tl.fromTo("#th-p{i}",{{opacity:0,scale:.4}},{{opacity:1,scale:1,duration:.2,ease:"back.out(2)"}},{.08 + i * .03:.3f});\n' for i in range(29))
   + f'tl.set("#th-9",{{textContent:"9",color:"{RED}"}},{L("tahan", t_9)});\ntl.set("#th-d",{{textContent:" / 29"}},{L("tahan", t_9)});\n'
   + f'tl.fromTo("#th-n",{{scale:1.25}},{{scale:1,duration:.3,ease:"back.out(2)",immediateRender:false}},{L("tahan", t_9)});\n'
   + "".join(f'tl.to("#th-g{i}",{{fill:"{RED}",duration:.1}},{L("tahan", t_9) + i * .05:.3f});\n' for i in range(9))
   + f'tl.to({json.dumps(["#th-p%d" % i for i in range(9, 29)])},{{opacity:.45,duration:.3}},{L("tahan", t_9) + .3});\n'
   + hide("#th-p") + pop("#th-p", L("tahan", t_war), 1.5, .3))

# ------------------------------------------------------------------ 05 HUJAH
t_buk = T("bukan"); t_dal = T("dalangi"); t_seg = T("hanya")
S["hujah"] = dict(css=r"""
#hj-c { position:absolute; left:80px; top:710px; width:920px; height:420px; } #hj-c .glass { inset:0; }
#hj-qm { position:absolute; left:46px; top:30px; font:900 170px "Inter"; line-height:1; color:#2f6bff; }
#hj-q1 { top:150px; font:900 58px "Inter"; line-height:1; letter-spacing:-2px; } #hj-q2 { top:250px; font:900 92px "Inter"; line-height:1; letter-spacing:-3px; color:#5b8cff; }
#hj-s { top:1175px; font:900 28px "Inter"; line-height:1; letter-spacing:5px; color:#8a93ad; }
""", html='<div class="kick">HUJAH KHALED NORDIN</div>' + portrait("hj-por", "khaled", 410, 400, 260)
    + '<div id="hj-c"><div class="glass"></div><div id="hj-qm">“</div><div class="c" id="hj-q1">Bukan TUDM yang dalangi…</div><div class="c" id="hj-q2">hanya segelintir</div></div>'
    + '<div class="c" id="hj-s">SIDANG MEDIA · 23 DIS 2026</div>',
js=hide("#hj-por") + pop("#hj-por", 0.1, 1.4, .3) + hide("#hj-c") + rise("#hj-c", L("hujah", t_buk) - .45, 80, .4)
   + hide("#hj-q1") + rise("#hj-q1", L("hujah", t_buk), 24, .3) + hide("#hj-q2") + pop("#hj-q2", L("hujah", t_seg), 1.4, .3)
   + hide("#hj-s") + rise("#hj-s", L("hujah", t_dal), 20, .3))

# ------------------------------------------------------------------ 06 BANDING MAS
t_jur = T("juruterbang"); t_dit = T("ditahan", after=t_jur); t_tak = T("tak ada"); t_smas = T("sindiket mas")
S["mas"] = dict(css=ROW_CSS + r"""
#root .vs { position:absolute; left:0; right:0; top:795px; text-align:center; }
""", html='<div class="kick">CONTOH YANG DIA BAGI</div>'
    + row("ms-1", 410, PLANE(RED, 88), "Anggota TUDM<br>ditahan", "pr", "NOV 2026")
    + row("ms-2", 600, f'<span style="color:{RED}">!</span>', "“Sindiket TUDM”", "pr", "MELEKAT", "border-color:rgba(229,72,77,.7);")
    + row("ms-3", 850, PLANE(BLUE2, 88), "Juruterbang MAS<br>ditahan", "pb", "JULAI 2026")
    + row("ms-4", 1040, f'<span style="color:{BLUE2}">?</span>', "“Sindiket MAS”", "pw", "TAK ADA", "border-color:rgba(91,140,255,.7);"),
js=slide("#ms-1", .08) + slide("#ms-2", .3) + slam("#ms-2-s", .55) + slide("#ms-3", L("mas", t_jur) - .1) + slam("#ms-3-s", L("mas", t_dit))
   + slide("#ms-4", L("mas", t_tak) - .1) + slam("#ms-4-s", L("mas", t_smas) + .1)
   + f'tl.to(["#ms-1","#ms-2"],{{opacity:.5,duration:.3}},{L("mas", t_jur)});\n')

# ------------------------------------------------------------------ 07 ISTILAH
t_seb = T("sebut", after=C_ISTILAH); t_sd = T("sindiket dadah"); t_bab = T("babitkan"); t_sal = T("salah guna")
S["istilah"] = dict(css=r"""
#is-o { position:absolute; left:120px; top:420px; width:840px; height:180px; } #is-o .glass { inset:0; }
#is-ot { top:58px; font:900 66px "Inter"; line-height:1; letter-spacing:-1px; }
#is-l { position:absolute; left:120px; top:84px; width:600px; height:12px; border-radius:6px; background:#e5484d; transform-origin:0 50%; }
#is-a { top:635px; font:900 84px "Inter"; line-height:1; color:#5b8cff; }
#is-n { position:absolute; left:80px; top:760px; width:920px; height:410px; } #is-n .glass { inset:0; border-color:rgba(91,140,255,.8); box-shadow:0 0 80px rgba(47,107,255,.35); }
#is-h { top:56px; font:900 94px "Inter"; line-height:1; letter-spacing:-3px; }
#is-1 { top:190px; font:700 46px "Inter"; line-height:1; color:#c9d6ff; } #is-2 { top:280px; }
""", html='<div class="kick">ISTILAH YANG DIA MINTA</div><div id="is-o"><div class="glass"></div><div class="c" id="is-ot">SINDIKET TUDM</div><div id="is-l"></div></div>'
    + '<div class="c" id="is-a">↓</div><div id="is-n"><div class="glass"></div><div class="c" id="is-h">SINDIKET DADAH</div><div class="c" id="is-1">membabitkan anggota TUDM</div>'
    + '<div class="c" id="is-2"><span class="pill pb" style="font-size:36px;padding:20px 40px">YANG SALAH GUNA ASET</span></div></div>',
js=strike("#is-l", L("istilah", T("minta"))) + f'tl.to("#is-o",{{opacity:.5,duration:.3}},{L("istilah", t_seb) + .2});\n'
   + hide("#is-a") + f'tl.fromTo("#is-a",{{opacity:0,y:-40}},{{opacity:1,y:0,duration:.25}},{L("istilah", t_seb)});\n'
   + hide("#is-n") + rise("#is-n", L("istilah", t_sd) - .15, 80, .38)
   + hide("#is-1") + rise("#is-1", L("istilah", t_bab), 24, .3) + hide("#is-2") + pop("#is-2", L("istilah", t_sal), 1.5, .3))

# ------------------------------------------------------------------ 08 SOALAN
t_sb = T("besar", after=C_SOAL); t_21b = T("21", after=C_SOAL); t_mm = T("macam mana"); t_ket = T("ketua"); t_dib = T("diburu")
S["soal"] = dict(css=ROW_CSS + r"""
#sl-q { top:680px; font:900 520px "Inter"; line-height:1; color:#e5484d; text-shadow:0 0 120px rgba(229,72,77,.5); }
#root .row .pill { font-size:32px; }
""", html='<div class="kick">YANG BELUM TERJAWAB</div>'
    + row("sl-1", 420, f'<span style="color:{RED}">1</span>', "Macam mana<br>boleh lepas?", "pr", "21 KALI")
    + row("sl-2", 620, f'<span style="color:{RED}">2</span>', "Ketua sindiket<br>yang disyaki", "pr", "DIBURU") + '<div class="c" id="sl-q">?</div>',
js=hide("#sl-q") + f'tl.fromTo("#sl-q",{{opacity:0,scale:.5,y:-160}},{{opacity:1,scale:1,y:-160,duration:.35,ease:"back.out(2)"}},{L("soal", t_sb) - .15});\n'
   + f'tl.to("#sl-q",{{y:130,scale:.85,duration:.45,ease:"power3.inOut"}},{L("soal", t_21b) - .3});\n'
   + slide("#sl-1", L("soal", t_21b) - .05) + slam("#sl-1-s", L("soal", t_21b) + .15) + f'tl.fromTo("#sl-1",{{scale:1}},{{scale:1.04,duration:.15,yoyo:true,repeat:1}},{L("soal", t_mm)});\n'
   + slide("#sl-2", L("soal", t_ket) - .1) + slam("#sl-2-s", L("soal", t_dib) - .15)
   + f'tl.to("#sl-q",{{scale:.92,duration:.7,yoyo:true,repeat:3,ease:"sine.inOut"}},{L("soal", t_21b) + .4});\n')

# ------------------------------------------------------------------ 09 PILIH (silent end card)
S["pilih"] = dict(css=r"""
#root .abc { position:absolute; left:60px; width:960px; height:290px; } #root .abc .glass { inset:0; }
#root .ab { position:absolute; left:50px; top:85px; width:120px; height:120px; border-radius:50%; box-shadow:0 0 0 5px #fff; font:900 64px "Inter"; line-height:120px; text-align:center; }
#root .at { position:absolute; left:220px; top:77px; font:900 66px "Inter"; line-height:1.05; letter-spacing:-1px; }
#pl-end { top:1080px; } #pl-nt { top:1225px; font:700 30px "Inter"; line-height:1.3; color:#8a93ad; }
""", html='<div class="kick">PADA KAU?</div>'
    + f'<div class="abc" id="pl-a" style="top:410px"><div class="glass" style="border-color:rgba(91,140,255,.75);box-shadow:0 0 70px rgba(47,107,255,.3)"></div><div class="ab" style="background:{BLUE}">A</div><div class="at">NAMA TU<br>TAK ADIL</div></div>'
    + f'<div class="abc" id="pl-b" style="top:740px"><div class="glass" style="border-color:rgba(229,72,77,.75);box-shadow:0 0 70px rgba(229,72,77,.3)"></div><div class="ab" style="background:{RED}">B</div><div class="at">NAMA BUKAN<br>ISU UTAMA</div></div>'
    + '<div class="c" id="pl-end"><span class="pill pw" style="font-size:40px;padding:26px 48px">A ATAU B? KOMEN ↓</span></div>'
    + '<div class="c" id="pl-nt">Suspek tidak bersalah sehingga<br>dibuktikan di mahkamah</div>',
js=hide("#pl-a") + rise("#pl-a", .2, 60, .35) + hide("#pl-b") + rise("#pl-b", .6, 60, .35) + hide("#pl-end") + pop("#pl-end", 1.15, 1.5, .32)
   + hide("#pl-nt") + rise("#pl-nt", 1.4, 16, .3) + 'tl.fromTo("#pl-end",{scale:1},{scale:1.06,duration:.4,yoyo:true,repeat:3,ease:"sine.inOut",immediateRender:false},1.9);\n')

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
KEY_RED = {"3", "tan", "syabu,", "RM156", "juta.", "21", "kali.", "9", "lepas?", "diburu.", "besar.", "besar"}
KEY_BLUE = {"Khaled", "Khaled,", "Nordin", "Hanya", "segelintir.", "dalangi.", "Labuan", "Tawau.", "MAS", "MAS.", "salah", "guna", "aset."}
def color(w):
    return RED if w["text"] in KEY_RED else BLUE2 if w["text"] in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("sindiket", "TUDM."), ("sindiket", "MAS."), ("Khaled", "Nordin"), ("Menteri", "Pertahanan."), ("Dalam", "Negeri"), ("Menteri", "Dalam"), ("salah", "guna"), ("RM156", "juta."), ("3", "tan"), ("hari", "terakhir"), ("sindiket", "dadah,")}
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
OVERRIDE = {"sindiket dadah yang babitkan anggota TUDM salah guna aset.": ["sindiket dadah", "yang babitkan anggota TUDM", "salah guna aset."]}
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
    nxt0 = groups[gi+1][0]["start"] - 0.06 if gi + 1 < len(groups) else VO_LEN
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
RED_ON = [(t_sin, .5), (t_kha, .15), (t_besar, .8), (C_PETA, .5), (t_21, .8), (C_TAHAN, .4), (t_9, .8), (C_HUJAH, 0), (C_MAS, .3), (C_ISTILAH, 0), (C_SOAL, .9), (C_PILIH, .45)]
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
#topbar {{ position:absolute; left:64px; top:236px; font:900 28px "Inter"; line-height:1; letter-spacing:3px; color:#8a93ad; z-index:12; }}
#topbar i {{ display:inline-block; width:14px; height:14px; border-radius:50%; background:#e5484d; margin-right:14px; vertical-align:2px; }}
.clk {{ position:absolute; right:56px; top:220px; font:900 26px "Inter"; line-height:1; letter-spacing:1px; color:#fff; padding:15px 20px; border-radius:60px; z-index:12; white-space:nowrap; }}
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
  <div class="clk" id="clk-a"><i></i>HARI TERAKHIR</div>
  <div class="clk" id="clk-b"><i></i>KES MASIH JALAN</div>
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
tl.to("#clk-a",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},0.3);
tl.to("#clk-a",{{opacity:0,duration:.1}},{C_SOAL + .1:.2f});
tl.fromTo("#clk-b",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{C_SOAL + .15:.2f});
tl.to("#clk-b",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},{t_dib:.2f});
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
json.dump({"scenes": SCENES, "beats": {k: v for k, v in globals().items() if k.startswith("t") and isinstance(v, (int, float)) and not isinstance(v, bool)}, "total": TOTAL},
          open(os.path.join(ROOT, "assets", "beats.json"), "w"), indent=1)
print("TOTAL", TOTAL); print(SCENES); print("groups:", len(groups)); print(" | ".join(gtxt(g) for g in groups))
