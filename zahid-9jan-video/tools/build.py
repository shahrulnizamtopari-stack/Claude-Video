#!/usr/bin/env python3
"""Build index.html + compositions/*.html for zahid-9jan-video ("Drag Masa?"), MERAH BIRU look.
Builder pattern from siasatan-video/tools/build.py. Beat times come from the transcript with T("phrase").
"""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                               os.path.join(ROOT, "assets", "voiceover.mp3")], capture_output=True, text=True).stdout)
TOTAL = round(VO_LEN + 2.4, 2)

# ------------------------------------------------------------------ transcript (spelling fixed by the approved script) + lookup
words = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
words = words.get("words", words) if isinstance(words, dict) else words
# {word} = blue, [word] = red key word. Same word count and order as the transcript.
SCRIPT = """Nak keluar kerajaan, [sehari] [je.] Nak buat keputusan lepas titah Agong? [16] [hari.]
Tengok tarikh ni. {19} {Disember,} Zahid kata UMNO {kekal} sampai Parlimen dibubarkan.
Dua hari lepas tu, dia umum [keluar.]
{24} {Disember,} Agong bertitah: Menteri dan timbalan menteri, {kekal.}
UMNO pula umum perhimpunan agung khas. Bila? [9] [Januari.]
Masa keluar, cukup {Majlis} {Tertinggi.} Bila nak kekal, kena tanya [perwakilan] [pula.] Itu soalan penganalisis.
Bekas orang kuat UMNO, Puad Zarkashi, lagi [pedas.] Katanya, ini untuk [jaga] [air] [muka] Zahid.
Jawapan UMNO? Perhimpunan agung tu {kuasa} {tertinggi} parti. Dan keputusan nanti {selaras} {dengan} {titah.}
Tapi {Johari} {Ghani} tak tunggu. Hari yang sama, dia {junjung} {titah.} {Kekal} {menteri.}
Jadi pada kau, ini ikut {prosedur} atau [drag] [masa?] Komen.""".split()
src_ = [w for w in words if w["text"].strip()]
assert len(src_) == len(SCRIPT), (len(src_), len(SCRIPT))
RAW = []
for w, s in zip(src_, SCRIPT):
    col = "#5b8cff" if s[0] == "{" else "#e5484d" if s[0] == "[" else None
    RAW.append(dict(text=s.strip("{}[]"), start=w["start"], end=w["end"], col=col))
key_ = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
def T(phrase, after=0.0):
    ps = [key_(p) for p in phrase.split()]
    for i in range(len(RAW) - len(ps) + 1):
        if RAW[i]["start"] >= after - .01 and all(key_(RAW[i + k]["text"]) == p for k, p in enumerate(ps)): return RAW[i]["start"]
    raise SystemExit(f"phrase not found: {phrase}")

IDS = ["hook", "d19", "d21", "titah", "pau", "mkt", "puad", "jawab", "johari", "pilih"]
STARTS = ["", "tengok", "dua hari", "24", "umno pula", "masa keluar", "bekas", "jawapan", "tapi johari", "jadi pada"]
CUTS = [0.0] + [T(p) - .1 for p in STARTS[1:]] + [TOTAL]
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

def stamp(sel, t, s=2.0, r=-7): return hide(sel) + f'tl.fromTo("{sel}",{{opacity:0,scale:{s},rotation:{r}}},{{opacity:1,scale:1,rotation:0,duration:.2,ease:"power4.in"}},{max(.02, t - .12):.3f});\n'
def slide(sel, t): return hide(sel) + f'tl.fromTo("{sel}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.38,ease:"power3.out"}},{t});\n'
def P(sel, t, s=1.5, d=.3): return hide(sel) + pop(sel, t, s, d)
def R(sel, t, y=50, d=.4): return hide(sel) + rise(sel, t, y, d)
BASE_CSS += """
#root .src { font:700 28px "Inter"; line-height:1.35; letter-spacing:1px; color:#8a93ad; }
#root .lbl { font:900 28px "Inter"; line-height:1; letter-spacing:6px; color:#8a93ad; }
#root .h { font:900 88px "Inter"; line-height:1.05; letter-spacing:-2px; }
#root .big { font:900 200px "Inter"; line-height:1; letter-spacing:-6px; }
#root .q { font:700 54px "Inter"; line-height:1.28; }
#root .full { position:absolute; inset:0; }
#root .tk { position:absolute; width:104px; height:104px; border-radius:50%; box-shadow:0 0 0 5px #fff; font:900 56px "Inter"; line-height:104px; text-align:center; }
"""
def tk(i, x, y, t, col): return f'<div class="tk" id="{i}" style="left:{x}px;top:{y}px;background:{col}">{t}</div>'
def glass(x, y, w, h, bd="", i=""): return f'<div class="glass" id="{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{"border-color:"+bd+";box-shadow:0 0 60px "+bd+"44" if bd else ""}"></div>'
def at(x, y, h, i="", cls=""): return f'<div id="{i}" class="{cls}" style="position:absolute;left:{x}px;top:{y}px">{h}</div>'

# ------------------------------------------------------------------ 01 HOOK
t1 = T("sehari"); t_lep = T("lepas"); t16 = T("16")
S["hook"] = dict(css="", html=portrait("hk-por", "zahid", 310, 350, 460, ring=RED)
    + '<div class="c" id="hk-p" style="top:770px"><span class="pill pr" style="font-size:44px;padding:24px 48px">SAMPAI 9 JANUARI?</span></div>'
    + '<div class="full" id="hk-a">' + glass(60, 920, 465, 270) + at(108, 968, "NAK KELUAR", cls="lbl") + at(104, 1030, "1 HARI", cls="h") + '</div>'
    + '<div class="full" id="hk-b">' + glass(555, 920, 465, 270, RED) + at(603, 968, "LEPAS TITAH", cls="lbl") + at(599, 1030, f'<span style="color:{RED}"><span id="hk-n">0</span> HARI</span>', cls="h") + '</div>',
js='tl.fromTo("#hk-por",{scale:1.12},{scale:1,duration:.6,ease:"power3.out"},0);\ntl.to("#hk-por",{scale:1.05,duration:3.6,ease:"none"},.6);\n'
   + 'tl.fromTo("#hk-p",{scale:1},{scale:1.09,duration:.15,yoyo:true,repeat:1},0.45);\n'
   + stamp("#hk-a", L("hook", t1)) + R("#hk-b", L("hook", t_lep), 70)
   + count_js("#hk-n", 0, 16, L("hook", t_lep) + .3, t16 - t_lep - .3, "Math.round(v)", "power1.in")
   + f'tl.fromTo("#hk-b",{{scale:1}},{{scale:1.07,duration:.14,yoyo:true,repeat:1,transformOrigin:"73% 55%"}},{L("hook", t16)});\n')

# ------------------------------------------------------------------ 02 19 DIS
t_19 = T("19"); t_zah = T("zahid"); t_kek = T("kekal"); t_par = T("parlimen")
S["d19"] = dict(css="", html='<div class="c" id="a-d" style="top:330px"><span class="pill pb" style="font-size:44px;padding:24px 48px">19 DISEMBER</span></div>'
    + portrait("a-por", "zahid", 80, 480, 230) + at(360, 545, "KEKAL", "a-k", "h")
    + '<div class="full" id="a-q">' + glass(60, 770, 960, 370) + at(115, 820, f'“...sehingga akhir penggal.<br>Maknanya <span id="a-b">sehingga Parlimen<br>dibubarkan.</span>”', cls="q")
    + at(115, 1062, "ZAHID HAMIDI · BERNAMA, 19 DIS 2026", cls="src") + '</div>',
js=P("#a-d", L("d19", T("tarikh"))) + P("#a-por", L("d19", t_zah), 1.4) + stamp("#a-k", L("d19", t_kek)) + R("#a-q", L("d19", t_kek) + .2, 80)
   + f'tl.to("#a-b",{{color:"{BLUE2}",duration:.25}},{L("d19", t_par)});\n')

# ------------------------------------------------------------------ 03 21 DIS
t_kel = T("keluar", after=ST["d21"])
S["d21"] = dict(css="", html='<div class="kick">DUA HARI KEMUDIAN</div>'
    + '<div style="position:absolute;left:150px;top:490px;width:780px;height:10px;border-radius:9px;background:linear-gradient(90deg,#2f6bff,#e5484d);transform-origin:0 50%" id="b-ln"></div>'
    + tk("b-19", 100, 443, "19", BLUE) + tk("b-21", 876, 443, "21", RED)
    + f'<div class="c big" id="b-k" style="top:700px;color:{BLUE2}">KEKAL</div><div class="c big" id="b-x" style="top:700px;color:{RED};text-shadow:0 0 90px rgba(229,72,77,.5)">KELUAR</div>'
    + '<div class="c src" id="b-s" style="top:960px">BN TARIK SOKONGAN · 21 DIS 2026</div>',
js='tl.fromTo("#b-ln",{scaleX:0},{scaleX:1,duration:.8,ease:"power2.inOut"},.1);\n' + P("#b-21", .85)
   + f'tl.to("#b-k",{{opacity:0,scale:.8,duration:.12}},{L("d21", t_kel) - .12:.3f});\n' + stamp("#b-x", L("d21", t_kel) + .05, 1.7) + R("#b-s", L("d21", t_kel) + .2, 20, .25))

# ------------------------------------------------------------------ 04 TITAH (calm, blue only)
t_tit = T("bertitah"); t_men = T("menteri", after=t_tit); t_kk = T("kekal", after=t_men)
S["titah"] = dict(css="#c-im{left:60px;top:390px;width:960px;height:440px;overflow:hidden}#c-im img{width:100%;height:100%;object-fit:cover;object-position:50% 100%}",
 html='<div class="kick">24 DISEMBER</div><div class="glass" id="c-im"><img id="c-i" src="../assets/photos/istana-bw.jpg"></div>'
    + '<div class="c lbl" id="c-l" style="top:880px">TITAH YANG DI-PERTUAN AGONG</div>'
    + f'<div class="c h" id="c-h" style="top:940px;font-size:80px">Menteri dan<br>timbalan menteri</div><div class="c" id="c-k" style="top:1140px"><span class="pill pb" style="font-size:46px;padding:22px 54px">KEKAL</span></div>'
    + '<div class="c src" style="top:1262px;font-size:24px;color:#8a93ad">Royal Press Office, 24 Dis 2026 · Foto: Azreey, CC BY-SA 4.0</div>',
js='tl.fromTo("#c-i",{scale:1.18},{scale:1,duration:4.5,ease:"none",transformOrigin:"50% 80%"},0);\n' + R("#c-l", L("titah", t_tit) - .3, 24) + R("#c-h", L("titah", t_men), 40) + P("#c-k", L("titah", t_kk), 1.3, .35))

# ------------------------------------------------------------------ 05 PAU: calendar 24 Dis -> 9 Jan
t_pau = T("perhimpunan"); t_bila = T("bila"); t_9 = T("9")
days = list(range(24, 32)) + list(range(1, 10)); cells = ""; cj = ""; t_c0 = L("pau", t_bila) - .35; t_c1 = L("pau", t_9)
for i, d in enumerate(days):
    x, y = 69 + (i % 6) * 160, 700 + (i // 6) * 160
    sub = "DIS" if i == 0 else "JAN" if i in (8, 16) else ""
    cells += f'<div class="glass dy" id="e-{i}" style="left:{x}px;top:{y}px">{d}<span>{sub}</span></div>'
    cj += f'tl.fromTo("#e-{i}",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.22,ease:"back.out(1.8)"}},{.2 + i * .045:.3f});\n'
    if 0 < i < 16: cj += f'tl.to("#e-{i}",{{backgroundColor:"#5a2030",color:"#fff",duration:.08}},{t_c0 + (t_c1 - t_c0) * i / 16:.3f});\n'
S["pau"] = dict(css='#root .dy{width:142px;height:142px;border-radius:26px;text-align:center;font:900 52px "Inter";line-height:136px;color:#8a93ad}#root .dy span{position:absolute;left:0;right:0;bottom:12px;font:900 22px "Inter";line-height:1;letter-spacing:3px}#e-0{background:#2f6bff!important;color:#fff!important}',
 html='<div class="kick">PERHIMPUNAN AGUNG KHAS UMNO</div>' + f'<div class="c big" style="top:390px"><span id="e-n">0</span></div><div class="c lbl" style="top:612px">HARI SELEPAS TITAH</div>' + cells,
js=cj + count_js("#e-n", 0, 16, round(t_c0, 3), round(t_c1 - t_c0, 3), "Math.round(v)", "none")
   + f'tl.to("#e-n",{{color:"{RED}",duration:.15}},{t_c1:.3f});\ntl.to("#e-16",{{backgroundColor:"{RED}",color:"#fff",boxShadow:"0 0 70px rgba(229,72,77,.8)",duration:.1}},{t_c1:.3f});\n'
   + f'tl.to("#e-16",{{scale:1.3,duration:.16,yoyo:true,repeat:1}},{t_c1 + .02:.3f});\ntl.to("#e-16",{{scale:1.12,duration:.2}},{t_c1 + .4:.3f});\n')

# ------------------------------------------------------------------ 06 MKT vs PERWAKILAN
t_mk = T("majlis"); t_nk = T("nak kekal", after=t_mk); t_wak = T("perwakilan"); t_soal = T("itu soalan")
S["mkt"] = dict(css="", html='<div class="kick">SIAPA YANG PUTUSKAN?</div>'
    + '<div class="full" id="f-a">' + glass(60, 400, 960, 220) + at(110, 446, "NAK KELUAR", cls="lbl") + at(110, 506, "Majlis Tertinggi", cls="q") + '</div>' + tk("f-t", 860, 458, "✓", BLUE)
    + '<div class="full" id="f-b">' + glass(60, 650, 960, 220, RED) + at(110, 696, "NAK KEKAL", cls="lbl") + at(110, 756, f'<span style="color:{RED}">Tanya perwakilan</span>', cls="q") + '</div>' + tk("f-u", 860, 708, "?", RED)
    + '<div id="f-q" class="c" style="top:920px"><div class="q" style="font-size:42px;padding:0 80px">“Mengapa keputusan majlis tertinggi memadai apabila mahu keluar, tetapi memerlukan mandat daripada perwakilan...”</div><div class="src" style="margin-top:26px">AHMAD ZAHARUDDIN SANI, PENGANALISIS · FMT, 24 DIS</div></div>',
js=slide("#f-a", .12) + P("#f-t", L("mkt", t_mk) + .3, 1.8) + slide("#f-b", L("mkt", t_nk)) + P("#f-u", L("mkt", t_wak), 1.8)
   + f'tl.to("#f-u",{{scale:1.14,duration:.35,yoyo:true,repeat:5,ease:"sine.inOut"}},{L("mkt", t_wak) + .4});\n' + R("#f-q", L("mkt", t_soal) - .15, 50))

# ------------------------------------------------------------------ 07 PUAD
t_pu = T("puad"); t_ped = T("pedas"); t_kat = T("katanya"); t_air = T("jaga air"); t_zz = T("zahid", after=t_air)
S["puad"] = dict(css="#g-sw{position:absolute;left:108px;top:830px;width:640px;height:126px;background:#e5484d;border-radius:12px;transform-origin:0 50%}",
 html='<div class="kick">SUARA DARI ORANG LAMA PARTI</div><div class="full" id="g-a">' + glass(60, 400, 960, 260)
    + at(110, 448, "PUAD ZARKASHI", cls="h") + at(114, 575, "BEKAS AHLI MAJLIS TERTINGGI UMNO", cls="src") + '</div>'
    + '<div class="full" id="g-b">' + glass(60, 710, 960, 390, RED) + at(110, 760, "KATANYA, PERHIMPUNAN KHAS INI UNTUK", cls="src") + '<div id="g-sw"></div>'
    + at(130, 840, "jaga air muka", "g-t", "h") + at(110, 1005, "FMT, 24 DIS · TERJEMAHAN DARIPADA “SAVE FACE”", cls="src") + '</div>' + portrait("g-z", "zahid", 795, 790, 180, ring=RED),
js=slide("#g-a", L("puad", T("umno", after=ST["puad"])) - .9) + f'tl.fromTo("#g-a",{{scale:1}},{{scale:1.04,duration:.14,yoyo:true,repeat:1,transformOrigin:"50% 28%"}},{L("puad", t_ped)});\n'
   + R("#g-b", L("puad", t_kat) - .05, 80) + f'tl.fromTo("#g-sw",{{scaleX:0}},{{scaleX:1,duration:.5,ease:"power2.inOut"}},{L("puad", t_air)});\n' + P("#g-z", L("puad", t_zz) - .05, 1.6))

# ------------------------------------------------------------------ 08 JAWAPAN UMNO
t_ph = T("perhimpunan", after=ST["jawab"]); t_ks = T("kuasa"); t_kp = T("dan keputusan"); t_sel = T("selaras")
S["jawab"] = dict(css="", html='<div class="kick">JAWAPAN UMNO</div><div class="c" id="h-p" style="top:390px"><span class="pill pb">ASYRAF WAJDI · SETIAUSAHA AGUNG</span></div>'
    + '<div class="full" id="h-a">' + glass(60, 520, 960, 260) + tk("", 110, 598, "1", BLUE) + at(260, 581, f'Perhimpunan agung =<br><span id="h-k">kuasa tertinggi</span> parti', cls="q") + '</div>'
    + '<div class="full" id="h-b">' + glass(60, 820, 960, 260) + tk("", 110, 898, "2", BLUE) + at(260, 881, f'Keputusan nanti<br><span id="h-s">selaras dengan titah</span>', cls="q") + '</div>'
    + '<div class="c src" id="h-r" style="top:1125px">KENYATAAN UMNO, 24 DIS 2026</div>',
js=P("#h-p", .1, 1.3) + slide("#h-a", L("jawab", t_ph) - .1) + f'tl.to("#h-k",{{color:"{BLUE2}",duration:.2}},{L("jawab", t_ks)});\n' + slide("#h-b", L("jawab", t_kp) - .05) + f'tl.to("#h-s",{{color:"{BLUE2}",duration:.2}},{L("jawab", t_sel)});\n' + R("#h-r", 1.0, 20))

# ------------------------------------------------------------------ 09 JOHARI
t_jo = T("johari"); t_tt = T("tak tunggu"); t_jj = T("junjung"); t_km = T("kekal", after=t_jj)
S["johari"] = dict(css="", html='<div class="kick">YANG TAK TUNGGU</div><div class="full" id="i-a">' + glass(60, 400, 960, 270)
    + '<div class="c h" style="top:444px">JOHARI GHANI</div><div class="c src" style="top:560px">NAIB PRESIDEN UMNO · MENTERI PELABURAN,<br>PERDAGANGAN DAN INDUSTRI</div></div>'
    + f'<div class="c big" id="i-n" style="top:715px;color:{BLUE2}">16</div><div class="c lbl" id="i-l" style="top:935px">HARI MENUNGGU</div>'
    + '<div class="c" id="i-j" style="top:1010px"><span class="pill pw">JUNJUNG TITAH</span></div><div class="c" id="i-k" style="top:1120px"><span class="pill pb" style="font-size:44px;padding:24px 50px">KEKAL MENTERI</span></div>',
js=R("#i-a", .06, 60) + hide("#i-n") + hide("#i-l") + f'tl.to(["#i-n","#i-l"],{{opacity:1,duration:.2}},{L("johari", t_tt) - .15});\n' + count_js("#i-n", 16, 0, L("johari", t_tt), .7, "Math.round(v)")
   + P("#i-j", L("johari", t_jj)) + stamp("#i-k", L("johari", t_km) + .05))

# ------------------------------------------------------------------ 10 PILIH
t_pro = T("prosedur"); t_ikut = T("ikut"); t_drag = T("drag"); t_kom = T("komen")
S["pilih"] = dict(css="", html='<div class="kick">PADA KAU?</div>' + portrait("j-z", "zahid", 420, 390, 240, ring="#ffffff", glow=False)
    + '<div class="full" id="j-a">' + glass(60, 700, 465, 400, BLUE) + at(110, 730, f'<span style="color:{BLUE2};font-size:150px">A</span>', cls="big") + at(110, 940, "Ikut<br>prosedur", cls="q") + '</div>'
    + '<div class="full" id="j-b">' + glass(555, 700, 465, 400, RED) + at(605, 730, f'<span style="color:{RED};font-size:150px">B</span>', cls="big") + at(605, 940, "Drag<br>masa", cls="q") + '</div>'
    + '<div class="c" id="j-e" style="top:1160px"><span class="pill pw" style="font-size:40px;padding:24px 48px">A ATAU B? KOMEN ↓</span></div>',
js=P("#j-z", .08, 1.4) + R("#j-a", L("pilih", t_ikut) - .05, 60) + R("#j-b", L("pilih", t_drag) - .1, 60) + P("#j-e", L("pilih", t_kom), 1.5)
   + f'tl.to("#j-a",{{scale:1.05,duration:.25,yoyo:true,repeat:1,transformOrigin:"27% 47%"}},{L("pilih", t_kom) + .6});\ntl.to("#j-b",{{scale:1.05,duration:.25,yoyo:true,repeat:1,transformOrigin:"73% 47%"}},{L("pilih", t_kom) + 1.15});\ntl.to("#j-e",{{scale:1.07,duration:.25,yoyo:true,repeat:1}},{L("pilih", t_kom) + 1.7});\n')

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
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("Majlis", "Tertinggi."), ("Puad", "Zarkashi,"), ("air", "muka"), ("perhimpunan", "agung"), ("titah", "Agong?"), ("Johari", "Ghani"), ("timbalan", "menteri,"), ("drag", "masa?")}
def split_bal(ws):
    if ln(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(ln(ws[:k]), ln(ws[k:])) + (40 if (ws[k-1]["text"], ws[k]["text"]) in NOBREAK else 0) + (12 if ws[k]["text"].lower().strip(",.") in ("ini", "pun", "lagi") else 0) + (8 if ws[k-1]["text"].lower() in ("di", "ke", "dan", "yang", "kat", "untuk", "daripada", "kepada", "pada", "ini") else 0))
    return split_bal(ws[:best]) + split_bal(ws[best:])
sents, cur = [], []
for j, w in enumerate(W_):
    cur.append(w); nxt = W_[j+1] if j + 1 < len(W_) else None
    if nxt is None or re.search(r"[.?!…:]$", w["text"]) or nxt["start"] - w["end"] > 0.35:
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
        c = w.get("col") or "#ffffff"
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
RED_ON = [(t16, .6), (ST["d19"], 0), (t_kel, .8), (ST["titah"], 0), (t_9, .8), (ST["mkt"], .2), (t_wak, .6), (t_air, .8), (ST["jawab"], 0), (t_drag, .7)]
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
  <div class="clk" id="clk-a"><i></i>TUNGGU 9 JAN</div>
  <div class="clk" id="clk-b"><i></i>TUNGGU 9 JAN</div>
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
{red_js}tl.set("#clk-a",{{opacity:0}},0);
tl.set("#clk-b",{{opacity:1,scale:1}},0);
tl.to("#clk-b",{{opacity:0,duration:.15}},{ST["titah"]:.2f});
tl.to("#clk-a",{{opacity:1,duration:.15}},{ST["titah"]:.2f});
tl.to("#clk-a",{{opacity:0,duration:.15}},{ST["pau"]:.2f});
tl.to("#clk-b",{{opacity:1,duration:.15}},{ST["pau"]:.2f});
tl.to("#clk-b",{{scale:1.22,duration:.16,yoyo:true,repeat:1}},{t_9:.2f});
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
