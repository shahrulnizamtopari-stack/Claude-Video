#!/usr/bin/env python3
"""Build index.html + compositions/*.html for siasatan-video ("Siasat Diri Sendiri?"), MERAH BIRU look + region map.
Builder pattern from bersatu-video/tools/build.py. Beat times come from the transcript with T("phrase").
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
MERGE = {("netan", "yahoo"): "Netanyahu", ("izen", "kot"): "Eisenkot", ("di", "lantik"): "dilantik"}
FIX = {"Eisencourt": "Eisenkot", "Likut": "Likud", "yalah": "ialah", "Desember": "Disember"}
RAW, i = [], 0
while i < len(RAW0):
    w = RAW0[i]; nx = RAW0[i + 1] if i + 1 < len(RAW0) else None
    key = (w["text"].lower().strip(",.?"), re.sub(r"[,.?!]", "", nx["text"].lower())) if nx else None
    if key in MERGE:
        tail = re.sub(r"^[^,.?!]*", "", nx["text"])
        RAW.append(dict(text=MERGE[key] + tail, start=w["start"], end=nx["end"])); i += 2; continue
    t = w["text"]
    for a, b in FIX.items(): t = t.replace(a, b)
    RAW.append(dict(text=t, start=w["start"], end=w["end"])); i += 1
RAW[0]["text"] = RAW[0]["text"].capitalize()
for k, w in enumerate(RAW):
    if w["text"] == "hakim." and RAW[k-1]["text"] == "ketua": RAW[k-1]["text"], w["text"] = "Ketua", "Hakim."
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
TOK = [norm(w["text"]) for w in RAW]
def T(phrase, after=0.0, end=False):
    ps = [norm(p) for p in phrase.split()]
    for i in range(len(TOK) - len(ps) + 1):
        if RAW[i]["start"] + 1e-6 < after: continue
        if all(TOK[i + k].startswith(p) for k, p in enumerate(ps)):
            return RAW[i + len(ps) - 1]["end"] if end else RAW[i]["start"]
    raise SystemExit(f"phrase not found: {phrase!r} after {after}")

C_UNDI = T("gadi") - 0.1
C_KAB = T("hari ini") - 0.1
C_PETA = T("kegagalan") - 0.1
C_PANG = T("dan dari") - 0.1
C_SAKSI = T("maksudnya") - 0.1
C_LIKUD = T("likud") - 0.1
C_TOLAK = T("lebih 3") - 0.1
C_PILIH = T("laporan") - 0.1
CUTS = [0.0, C_UNDI, C_KAB, C_PETA, C_PANG, C_SAKSI, C_LIKUD, C_TOLAK, C_PILIH, TOTAL]
IDS = ["hook", "undi", "kabinet", "peta", "panglima", "saksi", "likud", "tolak", "pilih"]
SCENES = [(i, round(CUTS[k], 3), round(CUTS[k + 1] - CUTS[k], 3)) for k, i in enumerate(IDS)]
ST = {sid: st for sid, st, _ in SCENES}
def L(sid, t): return round(max(0.02, t - ST[sid]), 3)

BLUE, BLUE2, RED, INK, DIM, DIM2 = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad", "#5b6582"
MAP = json.load(open(os.path.join(ROOT, "assets", "geo", "map.json")))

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

# ------------------------------------------------------------------ 01 HOOK (frame 0 = thumbnail)
t_diri = T("diri dia")
S["hook"] = dict(css=r"""
#hook-p1 { top:960px; } #hook-p2 { top:1090px; }
#hook-arc { position:absolute; left:770px; top:470px; overflow:visible; }
""", html=f"""
<div class="kick">PERDANA MENTERI ISRAEL · BAHARU</div>
{portrait("hook-por", "eisenkot", 310, 420, 460)}
<svg id="hook-arc" width="230" height="330" viewBox="0 0 230 330"><path id="hook-arcp" d="M40 300 C200 260 230 80 90 30" fill="none" stroke="{BLUE2}" stroke-width="14" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>
<path id="hook-head" d="M130 14L86 28L112 66" fill="none" stroke="{BLUE2}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" opacity="0"/></svg>
<div class="c" id="hook-p1"><span class="pill pw" style="font-size:46px;padding:24px 50px">PM BAHARU</span></div>
<div class="c" id="hook-p2"><span class="pill pr">SIASAT DIRI SENDIRI?</span></div>
""", js='tl.to("#hook-por",{scale:1.04,duration:3,ease:"none"},0);\n'
    + 'tl.fromTo("#hook-p1",{scale:1},{scale:1.08,duration:.14,yoyo:true,repeat:1},0.3);\n'
    + f'tl.to("#hook-arcp",{{strokeDashoffset:0,duration:.5,ease:"power2.inOut"}},{L("hook", T("siasatan"))});\n'
    + f'tl.to("#hook-head",{{opacity:1,duration:.1}},{L("hook", T("siasatan")) + .45});\n'
    + hide("#hook-p2") + pop("#hook-p2", L("hook", T("kena")), 1.7, .32)
    + f'tl.fromTo("#hook-p2",{{scale:1}},{{scale:1.08,duration:.2,yoyo:true,repeat:1,ease:"sine.inOut"}},{L("hook", t_diri) + .5});\n')

# ------------------------------------------------------------------ 02 UNDI 58-50
t58 = T("58"); t50 = T("50", after=t58); t_tumbang = T("tumbangkan")
S["undi"] = dict(css=r"""
#undi-n1, #undi-n2 { position:absolute; width:360px; text-align:center; font:900 130px "Inter"; line-height:1; letter-spacing:-4px; }
#undi-b1, #undi-b2 { position:absolute; width:180px; border-radius:18px 18px 0 0; transform-origin:50% 100%; }
#undi-p { top:1180px; }
#root .nm { position:absolute; width:360px; text-align:center; font:900 34px "Inter"; line-height:1; letter-spacing:3px; }
""", html='<div class="kick">UNDI PERCAYA · KNESSET · 10 DIS</div>'
    + portrait("undi-e", "eisenkot", 150, 420, 240) + portrait("undi-k", "netanyahu", 690, 420, 240, ring=RED, glow=False)
    + f'<div class="nm" style="left:90px;top:690px">EISENKOT</div><div class="nm" id="undi-kn" style="left:630px;top:690px">NETANYAHU</div>'
    + f'<div id="undi-b1" style="left:180px;top:800px;height:330px;background:{BLUE};box-shadow:0 0 60px rgba(47,107,255,.5)"></div>'
    + f'<div id="undi-b2" style="left:720px;top:845px;height:285px;background:{RED};opacity:.85"></div>'
    + '<div id="undi-n1" style="left:90px;top:860px">0</div><div id="undi-n2" style="left:630px;top:900px">0</div>'
    + '<div class="c" id="undi-p"><span class="pill pb">PM KE-15 ISRAEL</span></div>',
js=hide("#undi-e") + pop("#undi-e", 0.1, 1.4, .3) + hide("#undi-k") + pop("#undi-k", L("undi", T("netanyahu")) - .1, 1.4, .3)
   + f'tl.to(["#undi-k","#undi-kn"],{{opacity:.45,duration:.3}},{L("undi", t_tumbang) + .3});\n'
   + f'tl.fromTo("#undi-b1",{{scaleY:0}},{{scaleY:1,duration:.5,ease:"back.out(1.3)"}},{L("undi", t58)});\n'
   + count_js("#undi-n1", 0, 58, L("undi", t58), .6, "Math.round(v)")
   + f'tl.fromTo("#undi-b2",{{scaleY:0}},{{scaleY:1,duration:.5,ease:"back.out(1.3)"}},{L("undi", t50)});\n'
   + count_js("#undi-n2", 0, 50, L("undi", t50), .6, "Math.round(v)")
   + hide("#undi-p") + pop("#undi-p", L("undi", t_tumbang), 1.5, .3))

# ------------------------------------------------------------------ 03 KABINET LULUS
t_seb = T("sebulat")
S["kabinet"] = dict(css=r"""
#kab-card { left:90px; top:420px; width:900px; height:690px; }
#kab-l { top:480px; font:900 30px "Inter"; line-height:1; letter-spacing:7px; color:#8a93ad; }
#kab-h { top:560px; font:900 84px "Inter"; line-height:1.05; letter-spacing:-2px; }
#kab-d { top:830px; font:700 40px "Inter"; line-height:1.2; color:#8a93ad; }
#kab-p { top:1180px; }
""", html='<div class="kick">KABINET ISRAEL · 14 DIS 2026</div><div class="glass" id="kab-card"></div>'
    '<div class="c" id="kab-l">KEPUTUSAN PERTAMA</div>'
    '<div class="c" id="kab-h">SURUHANJAYA<br>SIASATAN<br><span style="color:#5b8cff">NEGARA</span></div>'
    '<div class="c" id="kab-d">siasatan rasmi tertinggi di Israel</div>'
    '<div class="c" id="kab-p"><span class="pill pb" style="font-size:36px;padding:24px 44px">LULUS · SEBULAT SUARA</span></div>',
js=rise("#kab-card", 0.0, 80, .45) + 'tl.fromTo("#kab-l",{opacity:0},{opacity:1,duration:.3},0.2);\n'
   + hide("#kab-h") + rise("#kab-h", L("kabinet", T("kabinet")), 40, .4)
   + hide("#kab-d") + rise("#kab-d", L("kabinet", T("lulus", after=C_KAB)), 30, .35)
   + hide("#kab-p") + 'tl.fromTo("#kab-p",{opacity:0,scale:1.8,rotation:-6},{opacity:1,scale:1,rotation:0,duration:.24,ease:"power4.in"},' + str(L("kabinet", t_seb)) + ');\n')

# ------------------------------------------------------------------ 04 PETA: 7 Oktober, then scope back to 2014
SH = MAP["shapes"]; POI = MAP["poi"]
MX, MY, MW = 40, 390, 1000          # map box on screen (viewBox 0 0 1000 956 -> 1:1)
mpos = lambda k: (MX + POI[k][0], MY + POI[k][1])
Z = 2.1
ZP = lambda p: (MX + POI['reim'][0] + (p[0] - POI['reim'][0]) * Z, MY + POI['reim'][1] + (p[1] - POI['reim'][1]) * Z)
gx, gy = mpos("reim")
def lab(t, k, dx, dy, col=DIM, size=28):
    x, y = (MX + k[0], MY + k[1]) if isinstance(k, (list, tuple)) else mpos(k)
    return f'<div class="mlab" style="left:{x+dx:.0f}px;top:{y+dy:.0f}px;color:{col};font-size:{size}px">{t}</div>'
t_keg = T("kegagalan"); t_okt = T("oktober"); t_7 = T("7", after=C_PETA); t_skop = T("skop"); t_2014 = T("bermula") + 0.6
t_2014 = T("2014", after=t_skop)
S["peta"] = dict(css=r"""
#peta-map { position:absolute; overflow:hidden; border-radius:36px; }
#peta-zoom { position:absolute; inset:0; transform-origin:%dpx %dpx; }
#root .mlab { position:absolute; font-family:"Inter"; font-weight:900; line-height:1; letter-spacing:5px; white-space:nowrap; }
#root .ring { position:absolute; width:56px; height:56px; margin:-28px 0 0 -28px; border-radius:50%%; border:3px solid #e5484d; }
#peta-pin { position:absolute; }
#peta-yr { position:absolute; left:70px; top:430px; font:900 170px "Inter"; line-height:1; letter-spacing:-6px; color:#fff; }
#peta-yrl { position:absolute; left:76px; top:610px; }
""" % (gx - MX, gy - MY), html='<div class="kick" id="peta-k1">ISRAEL · GAZA · 7 OKTOBER 2023</div>'
    f'<div id="peta-map" style="left:{MX}px;top:{MY}px;width:{MW}px;height:956px"><div id="peta-zoom">'
    f'<svg width="1000" height="956" viewBox="0 0 1000 956" style="position:absolute;left:0;top:0">'
    + "".join(f'<path d="{SH[k]}" fill="#0c1226" stroke="rgba(255,255,255,.13)" stroke-width="2"/>' for k in ("egypt", "jordan", "syria", "lebanon"))
    + f'<path id="peta-isr" d="{SH["israel"]}" fill="#16224a" stroke="{BLUE2}" stroke-width="3" style="filter:drop-shadow(0 0 14px rgba(47,107,255,.6))"/>'
    + f'<path d="{SH["westbank"]}" fill="#2a3352" stroke="rgba(3,4,7,.9)" stroke-width="2"/>'
    + f'<path id="peta-gaza" d="{SH["gaza"]}" fill="#2a3352" stroke="rgba(3,4,7,.9)" stroke-width="2"/>'
    + f'<circle cx="{POI["jerusalem"][0]}" cy="{POI["jerusalem"][1]}" r="9" fill="#fff"/>'
    + '</svg>'
    + "".join(f'<div class="ring" id="peta-r{i}" style="left:{POI["reim"][0]}px;top:{POI["reim"][1]}px"></div>' for i in range(3))
    + '</div></div>'
    + '<div id="peta-labs">' + lab("ISRAEL", [POI["telaviv"][0], POI["telaviv"][1]], 30, 170, INK, 30) + lab("GAZA", "gaza", -130, 12, RED, 28)
    + lab("TEBING BARAT", "jerusalem", 30, -150, DIM, 28) + lab("BAITULMAQDIS", "jerusalem", 24, -10, INK, 28)
    + lab("MESIR", [120, 820], 0, 0) + lab("JORDAN", [760, 640], 0, 0) + lab("LUBNAN", [560, 40], 0, 0) + lab("LAUT MEDITERANEAN", [30, 150], 0, 0, DIM2, 28) + '</div>'
    + '<div id="peta-zlabs">' + lab("GAZA", [ZP(POI["gaza"])[0] - MX, ZP(POI["gaza"])[1] - MY], -230, -20, RED, 52)
    + lab("ISRAEL", [ZP((470, 560))[0] - MX, ZP((470, 560))[1] - MY], 0, 0, INK, 40) + '</div>'
    + f'<div id="peta-pin" style="left:{gx-360}px;top:{gy-250}px"><span class="pill pr" style="font-size:28px;padding:16px 26px">7.10.2023 · SEMPADAN GAZA</span></div>'
    + '<div id="peta-yr">2023</div><div id="peta-yrl"><span class="pill pw" style="font-size:26px;padding:14px 24px">SKOP SIASATAN BERMULA</span></div>',
js=rise("#peta-map", 0.0, 50, .45)
   + 'tl.fromTo("#peta-labs",{opacity:0},{opacity:1,duration:.4},0.3);\n' + hide("#peta-zlabs")
   + f'tl.to("#peta-labs",{{opacity:0,duration:.25}},{L("peta", t_7) - .2});\n'
   + f'tl.to("#peta-zlabs",{{opacity:1,duration:.3}},{L("peta", t_7) + .45});\n'
   + f'tl.to("#peta-zlabs",{{opacity:0,duration:.2}},{L("peta", t_skop) - .15});\n'
   + f'tl.to("#peta-labs",{{opacity:1,duration:.4}},{L("peta", t_skop) + .6});\n'
   + f'tl.to("#peta-gaza",{{fill:"{RED}",duration:.25}},{L("peta", t_keg) + .1});\n'
   + "".join(f'tl.fromTo("#peta-r{i}",{{scale:.2,opacity:1}},{{scale:2.6,opacity:0,duration:1.1,ease:"power2.out",repeat:2}},{L("peta", t_keg) + .2 + i * .37:.3f});\n' for i in range(3))
   + hide(".ring")
   + f'tl.to("#peta-zoom",{{scale:{Z},duration:.7,ease:"power3.inOut"}},{L("peta", t_7) - .15});\n'
   + hide("#peta-pin") + pop("#peta-pin", L("peta", T("keselamatan")), 1.6, .3)
   + f'tl.to("#peta-pin",{{opacity:0,duration:.2}},{L("peta", t_skop) - .1});\n'
   + f'tl.to("#peta-zoom",{{scale:1,duration:.8,ease:"power3.inOut"}},{L("peta", t_skop) - .1});\n'
   + hide("#peta-yr") + hide("#peta-yrl")
   + f'tl.fromTo("#peta-yr",{{opacity:0,y:30}},{{opacity:1,y:0,duration:.3}},{L("peta", t_skop)});\n'
   + count_js("#peta-yr", 2023, 2014, L("peta", t_skop) + .1, max(.5, t_2014 - t_skop - .1), "Math.round(v)", "power1.inOut")
   + f'tl.to("#peta-yr",{{color:"{RED}",duration:.3}},{L("peta", t_2014)});\n'
   + f'tl.fromTo("#peta-yr",{{scale:1}},{{scale:1.12,duration:.14,yoyo:true,repeat:1,transformOrigin:"0% 50%"}},{L("peta", t_2014)});\n'
   + pop("#peta-yrl", L("peta", t_skop) + .2, 1.5, .3)
   + f'tl.to("#peta-gaza",{{fill:"#c93c45",duration:.2,yoyo:true,repeat:5}},{L("peta", t_2014)});\n')

# ------------------------------------------------------------------ 05 PANGLIMA (2015-2019 = Eisenkot)
t_15 = T("2015", after=C_PANG)
t_19 = T("2019", after=t_15)
t_ialah = T("ialah", after=C_PANG); t_eis = T("eisenkot", after=t_ialah)
bars, bjs = "", ""
for i, yr in enumerate(range(2014, 2024)):
    on = 2015 <= yr <= 2019; x = 95 + i * 92; h = 170
    bars += (f'<div id="pg-b{i}" style="position:absolute;left:{x}px;top:{1090-300}px;width:70px;height:300px;transform-origin:50% 100%">'
             f'<div id="pg-f{i}" style="position:absolute;left:0;bottom:0;width:70px;height:300px;border-radius:12px 12px 0 0;background:#1d2948;transform-origin:50% 100%"></div></div>'
             f'<div id="pg-l{i}" style="position:absolute;left:{x-15}px;width:100px;text-align:center;top:1110px;font:900 28px Inter;line-height:1;color:{DIM2}">{str(yr)[2:] if i not in (0, 9) else yr}</div>')
    bjs += f'tl.fromTo("#pg-f{i}",{{scaleY:0}},{{scaleY:{h/300:.3f},duration:.3,ease:"power2.out"}},{0.1 + i * .06:.2f});\n'
    if on:
        tt = L("panglima", t_15) + (yr - 2015) * max(.12, (t_19 - t_15) / 5)
        bjs += (f'tl.to("#pg-f{i}",{{scaleY:1,background:"{BLUE}",boxShadow:"0 0 40px rgba(47,107,255,.55)",duration:.25,ease:"back.out(1.6)"}},{tt:.3f});\n'
                f'tl.to("#pg-l{i}",{{color:"#ffffff",duration:.2}},{tt:.3f});\n')
S["panglima"] = dict(css=r"""
#pg-p { top:680px; }
#pg-r { position:absolute; left:187px; width:430px; text-align:center; top:1170px; font:900 28px "Inter"; line-height:1; letter-spacing:5px; color:#5b8cff; }
""", html='<div class="kick">KETUA TENTERA ISRAEL (IDF)</div>' + portrait("pg-por", "eisenkot", 380, 410, 240)
    + '<div class="c" id="pg-p"><span class="pill pr" style="font-size:36px;padding:22px 44px">DIA SENDIRI</span></div>' + bars
    + '<div id="pg-r">FEB 2015 – JAN 2019</div>',
js=bjs + hide("#pg-r") + rise("#pg-r", L("panglima", t_19), 20, .3)
   + hide("#pg-por") + 'tl.fromTo("#pg-por",{opacity:0,scale:1.6},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},' + str(L("panglima", t_eis)) + ');\n'
   + hide("#pg-p") + 'tl.fromTo("#pg-p",{opacity:0,scale:2.2,rotation:-8},{opacity:1,scale:1,rotation:0,duration:.22,ease:"power4.in"},' + str(L("panglima", t_eis) + .35) + ');\n')

# ------------------------------------------------------------------ 06 SAKSI
t_dia = T("dia dan", after=C_SAKSI); t_net = T("netanyahu", after=C_SAKSI); t_kete = T("keterangan", after=C_SAKSI)
S["saksi"] = dict(css=r"""
#sk-s1, #sk-s2 { position:absolute; width:400px; text-align:center; top:910px; }
#sk-line { position:absolute; left:0; top:990px; overflow:visible; }
#sk-c { top:1150px; }
""", html='<div class="kick">BOLEH DIPANGGIL BERI KETERANGAN</div>'
    + portrait("sk-e", "eisenkot", 90, 460, 400) + portrait("sk-n", "netanyahu", 590, 460, 400, ring=RED)
    + '<div id="sk-s1" style="left:90px"><span class="pill pw">SAKSI?</span></div><div id="sk-s2" style="left:590px"><span class="pill pw">SAKSI?</span></div>'
    + f'<svg id="sk-line" width="1080" height="160"><path id="sk-path" d="M290 10 C290 90 540 60 540 140 M790 10 C790 90 540 60 540 140" fill="none" stroke="{DIM2}" stroke-width="5" stroke-dasharray="16 12"/></svg>'
    + '<div class="c" id="sk-c"><span class="pill" style="background:rgba(14,18,32,.9);border:2px solid rgba(255,255,255,.18);font-size:28px">SURUHANJAYA SIASATAN</span></div>',
js=hide("#sk-e") + pop("#sk-e", max(.05, L("saksi", t_dia) - .1), 1.4, .3) + hide("#sk-n") + pop("#sk-n", L("saksi", t_net) - .1, 1.4, .3)
   + hide("#sk-s1") + pop("#sk-s1", L("saksi", t_net) + .5, 1.6, .28) + hide("#sk-s2") + pop("#sk-s2", L("saksi", t_net) + .7, 1.6, .28)
   + hide("#sk-line") + f'tl.to("#sk-line",{{opacity:1,duration:.3}},{L("saksi", t_kete) - .4});\n'
   + f'tl.fromTo("#sk-path",{{strokeDashoffset:0}},{{strokeDashoffset:-112,duration:2,ease:"none"}},{L("saksi", t_kete) - .4});\n'
   + hide("#sk-c") + pop("#sk-c", L("saksi", t_kete) - .2, 1.4, .3))

# ------------------------------------------------------------------ 07 LIKUD
t_berat = T("berat", after=C_LIKUD); t_hakim = T("ketua hakim", after=C_LIKUD); t_itu = T("itu dakwaan", after=C_LIKUD)
S["likud"] = dict(css=r"""
#lk-card { left:80px; top:720px; width:920px; height:330px; }
#lk-qm { position:absolute; left:130px; top:740px; font:900 150px "Inter"; color:#2f6bff; line-height:1; }
#lk-q { top:820px; font:900 86px "Inter"; line-height:1.05; letter-spacing:-2px; }
#lk-red { color:#fff; }
#lk-h { top:1090px; font:900 28px "Inter"; line-height:1; letter-spacing:6px; color:#8a93ad; }
#lk-p { top:1170px; }
""", html='<div class="kick">PARTI LIKUD · NETANYAHU</div>' + portrait("lk-por", "netanyahu", 420, 400, 240, ring=RED, glow=False)
    + '<div id="lk-qb"><div class="glass" id="lk-card"></div><div id="lk-qm">“</div><div class="c" id="lk-q">siasatan ni <span id="lk-red">berat<br>sebelah</span></div></div>'
    + '<div class="c" id="lk-h">KETUA HAKIM → LANTIK PANEL</div>'
    + '<div class="c" id="lk-p"><span class="pill pw">DAKWAAN · BELUM DIBUKTIKAN</span></div>',
js=hide("#lk-por") + pop("#lk-por", 0.1, 1.4, .3)
   + hide("#lk-qb") + rise("#lk-qb", max(.2, L("likud", t_berat) - .7), 90, .45)
   + f'tl.to("#lk-red",{{color:"{RED}",duration:.2}},{L("likud", t_berat)});\n'
   + hide("#lk-h") + rise("#lk-h", L("likud", t_hakim) - .1, 20, .3)
   + hide("#lk-p") + pop("#lk-p", L("likud", t_itu), 1.5, .3)
   + f'tl.to("#lk-qb",{{opacity:.45,duration:.3}},{L("likud", t_itu)});\n')

# ------------------------------------------------------------------ 08 TOLAK -> LULUS
t_tolak = T("tolak", after=C_TOLAK); t_kb = T("kerajaan bertukar", after=C_TOLAK); t_arah = T("arah", after=C_TOLAK)
rows, rjs = "", ""
for i, (yr, ok) in enumerate([("2023", 0), ("2024", 0), ("2025", 0), ("2026", 1)]):
    y = 430 + i * 175
    bd = "border-color:rgba(91,140,255,.7);box-shadow:0 0 60px rgba(47,107,255,.3)" if ok else ""
    rows += (f'<div id="tl-r{i}" style="position:absolute;left:0;top:0;width:1080px;height:1920px">'
             f'<div class="glass" style="left:90px;top:{y}px;width:900px;height:145px;{bd}"></div>'
             f'<div style="position:absolute;left:140px;top:{y+38}px;font:900 64px Inter;line-height:1;color:{INK if ok else DIM}">{yr}</div>'
             f'<div style="position:absolute;left:330px;top:{y+56}px;font:700 30px Inter;line-height:1;color:{DIM}">siasatan negara</div></div>'
             f'<div id="tl-s{i}" style="position:absolute;right:140px;top:{y+38}px"><span class="pill {"pb" if ok else "pr"}">{"LULUS" if ok else "DITOLAK"}</span></div>')
    t_in = (L("tolak", t_kb) if ok else 0.1 + i * .25)
    t_st = (L("tolak", t_arah) if ok else L("tolak", t_tolak) + i * .22)
    rjs += (hide(f"#tl-r{i}") + f'tl.fromTo("#tl-r{i}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.4,ease:"power3.out"}},{t_in:.3f});\n'
            + hide(f"#tl-s{i}") + f'tl.fromTo("#tl-s{i}",{{opacity:0,scale:2.2,rotation:-8}},{{opacity:1,scale:1,rotation:0,duration:.22,ease:"power4.in"}},{t_st:.3f});\n')
S["tolak"] = dict(css="", html='<div class="kick">SIASATAN NEGARA · 7 OKTOBER</div>' + rows, js=rjs)

# ------------------------------------------------------------------ 09 PILIH (ending)
t_lap = T("laporan"); t_bong = T("bongkar", after=t_lap); t_netE = T("netanyahu", after=t_bong); t_eisE = T("eisenkot", after=t_netE)
S["pilih"] = dict(css=r"""
#pl-a .glass { border-color:rgba(229,72,77,.7); box-shadow:0 0 70px rgba(229,72,77,.3); }
#pl-b .glass { border-color:rgba(91,140,255,.7); box-shadow:0 0 70px rgba(47,107,255,.3); }
#root .ab { position:absolute; left:110px; width:110px; height:110px; border-radius:50%; box-shadow:0 0 0 5px #fff; font:900 60px "Inter"; line-height:110px; text-align:center; }
#root .at { position:absolute; left:260px; font:900 64px "Inter"; line-height:1.05; letter-spacing:-1px; }
#pl-lap { top:400px; }
#pl-end { top:1240px; }
""", html='<div class="kick">PERSOALANNYA…</div>'
    '<div class="c" id="pl-lap"><span class="pill pw" style="font-size:28px;padding:16px 30px">LAPORAN AWAL · ±DIS 2027</span></div>'
    f'<div id="pl-a" style="position:absolute;inset:0"><div class="glass" style="left:60px;top:500px;width:960px;height:320px"></div>'
    f'<div class="ab" style="top:605px;background:{RED}">A</div><div class="at" style="top:590px">ZAMAN<br>NETANYAHU?</div>'
    + portrait("pl-pn", "netanyahu", 790, 560, 200, ring=RED, glow=False) + '</div>'
    f'<div id="pl-b" style="position:absolute;inset:0"><div class="glass" style="left:60px;top:860px;width:960px;height:320px"></div>'
    f'<div class="ab" style="top:965px;background:{BLUE}">B</div><div class="at" style="top:950px">EISENKOT<br>SENDIRI?</div>'
    + portrait("pl-pe", "eisenkot", 790, 920, 200, glow=False) + '</div>'
    + '<div class="c" id="pl-end"><span class="pill pw">KAU RASA A ATAU B? KOMEN ↓</span></div>',
js=hide("#pl-lap") + pop("#pl-lap", 0.15, 1.5, .3)
   + f'tl.to("#pl-lap",{{opacity:.5,duration:.3}},{L("pilih", t_bong) - .5});\n'
   + hide("#pl-a") + rise("#pl-a", L("pilih", t_netE) - .25, 60, .4)
   + hide("#pl-b") + rise("#pl-b", L("pilih", t_eisE) - .25, 60, .4)
   + hide("#pl-end") + pop("#pl-end", L("pilih", VO_LEN) - .6, 1.5, .35)
   + f'tl.fromTo("#pl-end",{{scale:1}},{{scale:1.06,duration:.45,yoyo:true,repeat:1,ease:"sine.inOut"}},{L("pilih", VO_LEN) - .1});\n')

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
KEY_RED = {"diri", "dia", "sendiri.", "tumbangkan", "50.", "kegagalan", "keselamatan", "7", "Oktober.", "2014.", "berat", "sebelah",
           "belum", "dibuktikan.", "tolak", "Netanyahu", "Netanyahu."}
KEY_BLUE = {"Gadi", "Eisenkot.", "58,", "sebulat", "suara.", "Eisenkot", "2015", "2019,", "arah", "pun", "bertukar.", "Laporan", "awal"}
RED_ONLY_AFTER = {"diri": 5.0, "dia": 5.0, "sendiri.": 5.0}   # "dia" is common: colour only in the hook phrase
def color(w):
    t = w["text"]
    if t in RED_ONLY_AFTER and not (RED_ONLY_AFTER[t] <= w["start"] <= 6.6): return None
    if t == "Netanyahu" or t == "Netanyahu.": return RED
    return RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
MAXC = 30
def ln(ws): return len(" ".join(x["text"] for x in ws))
NOBREAK = {("Ketua", "Hakim."), ("ketua", "tentera"), ("berat", "sebelah"), ("sebulat", "suara."), ("Perdana", "Menteri"), ("Gadi", "Eisenkot.")}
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
OVERRIDE = {"Likud pula, dakwa siasatan ini berat sebelah": ["Likud pula, dakwa", "siasatan ini berat sebelah"]}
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
RED_ON = [(t_diri, .5), (C_UNDI, 0), (t_keg, .8), (C_PANG, 0), (C_LIKUD, .7), (C_TOLAK, .35), (t_kb, 0), (t_netE, .6)]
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
  <div id="topbar"><i></i>ISRAEL 2026 · ISU SEMASA</div>
  <div class="clk" id="clk-a"><i></i>HARI KE-4</div>
  <div class="clk" id="clk-b"><i></i>SKOP SEJAK 2014</div>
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
tl.to("#clk-a",{{opacity:0,duration:.1}},{t_2014:.2f});
tl.fromTo("#clk-b",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.3,ease:"back.out(2.2)"}},{t_2014 + .05:.2f});
tl.to("#clk-b",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},{t_15:.2f});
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
