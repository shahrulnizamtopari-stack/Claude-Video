#!/usr/bin/env python3
"""Build index.html + compositions/*.html for kerusi128-video ("128 Kerusi: Bubar atau Kekal?"): MERAH BIRU cards over a
satellite map and 3D worlds (Dewan Rakyat, Cabinet, letters, ballot box). 3D and map timing: assets/{shots,world}.js."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN, TOTAL = 57.6, 59.6
CUT = [("hook", 0), ("langkawi", 5.92), ("lapor", 9.36), ("kekal", 16.16), ("zahid", 24.30), ("nasihat", 26.94), ("surat", 33.54), ("umno", 37.48), ("pas", 44.06), ("tarik", 46.94), ("pilih", 51.40)]
SCENES = [(s, t, round((CUT[i+1][1] if i + 1 < len(CUT) else TOTAL) - t, 3)) for i, (s, t) in enumerate(CUT)]
ST = dict(CUT)
def L(sid, t): return round(max(0.02, t - ST[sid]), 3)
BLUE, BLUE2, RED, INK, DIM = "#2f6bff", "#5b8cff", "#e5484d", "#eef0ff", "#8a93ad"

BASE_CSS = r"""
#root { position:absolute; inset:0; color:#eef0ff; font-family:"Inter",sans-serif; }
#root .cam { position:absolute; inset:0; }
#root .kick { position:absolute; left:0; right:0; top:318px; text-align:center; font:900 28px "Inter"; line-height:1; letter-spacing:8px; color:#a3abc4; text-shadow:0 2px 14px #000; }
#root .c { position:absolute; left:0; right:0; text-align:center; }
#root .h { position:absolute; left:40px; right:40px; text-align:center; font:900 96px "Inter"; line-height:1.05; letter-spacing:-3px; text-shadow:0 6px 40px rgba(0,0,0,.7); }
#root .pill { display:inline-block; font:900 32px "Inter"; line-height:1; letter-spacing:2px; color:#fff; padding:20px 38px; border-radius:60px; white-space:nowrap; }
#root .pb { background:#2f6bff; box-shadow:0 0 48px rgba(47,107,255,.55); }
#root .pr { background:#e5484d; box-shadow:0 0 48px rgba(229,72,77,.5); }
#root .pw { background:#fff; color:#0a0f1f; box-shadow:0 0 40px rgba(255,255,255,.36); }
#root .glass { position:absolute; background:rgba(12,16,30,.86); border:2px solid rgba(255,255,255,.12); border-radius:32px; box-shadow:0 24px 70px rgba(0,0,0,.5); }
#root .note { position:absolute; left:0; right:0; text-align:center; font:700 28px "Inter"; line-height:1.4; color:#a3abc4; }
#root .por { position:absolute; border-radius:50%; overflow:hidden; background:#1d2948; }
#root .por img { display:block; width:100%; height:100%; object-fit:cover; filter:grayscale(1) contrast(1.06); }
#root .big { position:absolute; text-align:center; font:900 280px "Inter"; line-height:1; letter-spacing:-12px; }
"""
def portrait(pid, name, x, y, size, ring=BLUE, glow=True):
    sh = f"box-shadow:0 0 0 {max(5, size // 40)}px {ring}" + (f",0 0 {size // 3}px {ring}88" if glow else "")
    return f'<div class="por" id="{pid}" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;{sh}"><img src="../assets/photos/{name}.jpg"></div>'
def count_js(sel, a, b, t, d, fmt, e="power2.out"):
    return (f'{{const el=document.querySelector("{sel}");const o={{v:{a}}};tl.fromTo(o,{{v:{a}}},{{v:{b},duration:{d},ease:"{e}",onUpdate:()=>{{const v=o.v;el.textContent={fmt};}}}},{t});}}\n')
def hide(sel): return f'tl.set("{sel}",{{opacity:0}},0);\n'
def pop(sel, t, s=1.45, d=.3): return hide(sel) + f'tl.fromTo("{sel}",{{opacity:0,scale:{s}}},{{opacity:1,scale:1,duration:{d},ease:"back.out(2.2)",immediateRender:false}},{t});\n'
def rise(sel, t, y=70, d=.42): return hide(sel) + f'tl.fromTo("{sel}",{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:"power3.out",immediateRender:false}},{t});\n'
def out(sel, t, d=.18): return f'tl.to("{sel}",{{opacity:0,duration:{d}}},{t});\n'
def bump(sel, t, s=1.1, d=.14): return f'tl.fromTo("{sel}",{{scale:1}},{{scale:{s},duration:{d},yoyo:true,repeat:1,ease:"sine.inOut",immediateRender:false}},{t});\n'
def shake(sel, t, a=12, n=7): return f'tl.fromTo("{sel}",{{x:0}},{{x:{a},duration:.035,yoyo:true,repeat:{n},ease:"none",immediateRender:false}},{t});\n'
S = {}

SH = "text-shadow:0 6px 50px rgba(0,0,0,.8)"
def pill(pid, cls, top, txt, fs=42, extra=""): return f'<div class="c" id="{pid}" style="top:{top}px;{extra}"><span class="pill {cls}" style="font-size:{fs}px">{txt}</span></div>'

# 01 HOOK: seats light up to 128; frame 0 is complete (number + chamber)
S["hook"] = dict(css="", html=f'<div class="kick">SOKONGAN DI PARLIMEN</div><div class="c" id="hk-n" style="top:356px;font:900 310px Inter;line-height:1;letter-spacing:-16px;{SH}">128</div>'
    f'<div class="c" id="hk-s" style="top:664px;font:900 62px Inter;line-height:1;letter-spacing:12px;{SH}">KERUSI</div>' + pill("hk-d", "pr", 660, "DAKWAAN PERDANA MENTERI", 40)
    + portrait("hk-p", "anwar-sq", 390, 1070, 300) ,
js=bump("#hk-n", .32, 1.08, .14) + bump("#hk-n", 1.15, 1.1, .14) + out("#hk-s", 3.2, .12) + pop("#hk-d", 3.38, 1.5) + pop("#hk-p", 3.86, 1.4) + bump("#hk-p", 4.85, 1.06))

# 02 LANGKAWI: map dives to the island; the question gets stamped
S["langkawi"] = dict(css="", html='<div class="kick">JUMAAT · 25 DIS 2026</div>' + pill("lk-a", "pw", 384, "PETANG TADI, DI LANGKAWI") + pill("lk-q", "pr", 384, "BUBAR PARLIMEN?", 60)
    + f'<div class="c" id="lk-t" style="top:1010px"><span style="display:inline-block;transform:rotate(-7deg);font:900 128px Inter;line-height:1;letter-spacing:-2px;color:#fff;border:14px solid #fff;border-radius:26px;padding:20px 46px;background:{RED};box-shadow:0 30px 90px rgba(0,0,0,.7)">DITOLAK</span></div>',
js=pop("#lk-a", L("langkawi", 6.12), 1.35) + out("#lk-a", L("langkawi", 7.75), .1) + pop("#lk-q", L("langkawi", 7.9), 1.5) + pop("#lk-t", L("langkawi", 8.46), 2.4, .22) + shake("#langkawi-cam", L("langkawi", 8.58), 12, 7))

# 03 LAPOR: reporters; two sources, then the answer
def news(nid, x, name): return (f'<div id="{nid}" style="position:absolute;left:{x}px;top:392px;width:460px;height:250px;border-radius:30px;background:#eef0ff;color:#0a0f1f;box-shadow:0 30px 90px rgba(0,0,0,.6)"><div style="position:absolute;left:0;right:0;top:0;height:18px;border-radius:30px 30px 0 0;background:{BLUE}"></div>'
    f'<div style="position:absolute;left:40px;top:52px;font:900 62px Inter;line-height:1;letter-spacing:-2.5px">{name}</div><div style="position:absolute;left:40px;right:40px;bottom:36px;height:12px;border-radius:6px;background:#c4cde6"></div></div>')
S["lapor"] = dict(css="", html='<div class="kick" id="lr-k">MENURUT LAPORAN</div>' + news("lr-a", 60, "Utusan<br>Malaysia") + news("lr-b", 560, "Sinar<br>Harian") + '<div class="kick" id="lr-k2">SEMUA TUNGGU JAWAPAN</div>'
    + portrait("lr-p", "anwar-sq", 350, 392, 380) + pill("lr-j", "pb", 800, "ANWAR JAWAB", 48) + pill("lr-t", "pw", 800, "SEHARI LEPAS TITAH AGONG", 42),
js=rise("#lr-a", L("lapor", 10.0), 90, .35) + rise("#lr-b", L("lapor", 11.25), 90, .35) + out("#lr-a,#lr-b,#lr-k", L("lapor", 11.96), .12) + hide("#lr-k2") + f'tl.to("#lr-k2",{{opacity:1,duration:.15}},{L("lapor", 12.1)});\n'
   + pop("#lr-p", L("lapor", 12.08), 1.3) + pop("#lr-j", L("lapor", 13.1), 1.5) + out("#lr-j", L("lapor", 14.55), .1) + pop("#lr-t", L("lapor", 14.72), 1.4) + bump("#lr-p", L("lapor", 15.3), 1.05))

# 04 KEKAL: Cabinet table, blue plates light up one by one
S["kekal"] = dict(css="", html='<div class="kick">TITAH · 24 DIS 2026</div>' + pill("kk-a", "pb", 384, "ANWAR JUNJUNG TITAH", 48) + f'<div class="h" id="kk-h" style="top:372px;font-size:104px;letter-spacing:-4px">Menteri lain<br>kekal</div>' + pill("kk-p", "pw", 1130, "POLITIK STABIL", 50) + pill("kk-e", "pw", 1246, "EKONOMI STABIL", 50),
js=pop("#kk-a", L("kekal", 17.5), 1.4) + out("#kk-a", L("kekal", 20.85), .12) + pop("#kk-h", L("kekal", 21.0), 1.35) + bump("#kk-h", L("kekal", 21.6), 1.07) + pop("#kk-p", L("kekal", 22.3), 1.4) + pop("#kk-e", L("kekal", 23.45), 1.4))

# 05 ZAHID: the red spot
S["zahid"] = dict(css="", html='<div class="kick">TAPI UNTUK SEORANG INI</div>' + portrait("zh-p", "zahid-sq", 84, 384, 300, ring=RED) + f'<div id="zh-n" style="position:absolute;left:430px;top:436px;width:600px;font:900 78px Inter;line-height:1.02;letter-spacing:-3px;{SH}">Ahmad Zahid<br>Hamidi<div style="font:700 36px Inter;line-height:1;letter-spacing:0;color:#d5daee;margin-top:22px">Presiden UMNO</div></div>',
js=pop("#zh-p", L("zahid", 24.72), 1.4) + rise("#zh-n", L("zahid", 24.95), 50, .3) + shake("#zahid-cam", L("zahid", 24.7), 8, 5))

# 06 NASIHAT: advice sent to the palace (advice, not yet a decision)
S["nasihat"] = dict(css="", html='<div class="kick">KATA ANWAR</div><div id="ns-w" style="position:absolute;left:64px;top:384px;width:952px;height:468px;border-radius:34px;overflow:hidden;border:4px solid rgba(255,255,255,.75);box-shadow:0 30px 90px rgba(0,0,0,.6);background:#0f1a3a">'
    '<img id="ns-i" src="../assets/photos/istana.jpg" style="position:absolute;left:0;top:0;width:952px;height:468px;object-fit:cover;filter:grayscale(1) brightness(2.6) contrast(.82)"><div style="position:absolute;inset:0;background:#2f6bff;mix-blend-mode:multiply;opacity:.6"></div><div style="position:absolute;left:30px;top:28px;font:900 32px Inter;line-height:1;letter-spacing:3px;text-shadow:0 2px 12px #000,0 0 20px #000">ISTANA NEGARA</div></div>'
    + pill("ns-a", "pb", 812, "NASIHAT KEPADA AGONG", 42)
    + '<div id="ns-f" style="position:absolute;left:0;top:0;width:1080px;height:1920px"><svg style="position:absolute;left:490px;top:900px" width="100" height="110" viewBox="0 0 100 110"><g id="ns-u" fill="none" stroke="#fff" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"><path d="M20 50L50 20L80 50"/><path d="M20 92L50 62L80 92" opacity=".55"/></g></svg>' + portrait("ns-b", "anwar-sq", 395, 1040, 290) + '</div>'
    + '<div class="glass" id="ns-c" style="left:64px;top:930px;width:952px;height:400px;background:rgba(10,14,28,.94);border-color:rgba(255,255,255,.32)">' + portrait("ns-p", "zahid-sq", 40, 50, 190, ring=RED, glow=False)
    + f'<div style="position:absolute;left:276px;top:52px;font:700 38px Inter;line-height:1.2;color:#b9c4e4">Terima peletakan jawatan</div><div style="position:absolute;left:276px;top:112px;font:900 66px Inter;line-height:1.06;letter-spacing:-2.5px">Ahmad Zahid</div><div style="position:absolute;left:40px;bottom:44px;font:900 58px Inter;line-height:1.2;letter-spacing:-2px">sebagai <span id="ns-k" style="background:linear-gradient({RED},{RED}) no-repeat 0 0/0% 100%;padding:0 14px;border-radius:10px">Timbalan PM</span></div></div>',
js=rise("#ns-w", .1, 90, .45) + pop("#ns-f", L("nasihat", 27.15), 1.2) + f'tl.fromTo("#ns-u",{{y:12}},{{y:-10,duration:.3,yoyo:true,repeat:5,ease:"sine.inOut"}},{L("nasihat", 27.3)});\n' + out("#ns-f", L("nasihat", 29.22), .14) + f'tl.fromTo("#ns-i",{{scale:1.02}},{{scale:1.16,duration:6.4,ease:"none"}},0);\n' + pop("#ns-a", L("nasihat", 27.85), 1.4) + rise("#ns-c", L("nasihat", 29.4), 110, .42) + bump("#ns-c", L("nasihat", 30.3), 1.025) + f'tl.fromTo("#ns-k",{{backgroundSize:"0% 100%"}},{{backgroundSize:"100% 100%",duration:.7,ease:"power1.inOut"}},{L("nasihat", 32.25)});\n')

# 07 SURAT: the empty chair
S["surat"] = dict(css="", html='<div class="kick">SEBABNYA</div>' + pill("sr-a", "pw", 384, "ZAHID SENDIRI HANTAR SURAT", 44) + f'<div class="h" id="sr-h" style="top:372px;font-size:126px;letter-spacing:-5px">Hilang<br>keyakinan</div>',
js=pop("#sr-a", L("surat", 34.45), 1.35) + out("#sr-a", L("surat", 36.1), .1) + pop("#sr-h", L("surat", 36.25), 1.5) + shake("#surat-cam", L("surat", 36.35), 11, 7))

# 08 UMNO: twelve letters
MIC = f'<svg style="position:absolute;left:36px;top:36px" width="116" height="116" viewBox="0 0 116 116"><circle cx="58" cy="58" r="58" fill="{BLUE}"/><path d="M58 26a17 17 0 0 1 17 17v14a17 17 0 0 1-34 0V43a17 17 0 0 1 17-17zM30 56a28 28 0 0 0 56 0M58 84v13" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/></svg>'
S["umno"] = dict(css="", html='<div class="kick">DI PIHAK UMNO</div><div class="glass" id="um-c" style="left:64px;top:384px;width:952px;height:188px;background:rgba(10,14,28,.94);border-color:rgba(255,255,255,.32)">' + MIC
    + '<div style="position:absolute;left:186px;top:46px;font:900 54px Inter;line-height:1;letter-spacing:-2px">Asyraf Wajdi Dusuki</div><div style="position:absolute;left:188px;top:116px;font:700 34px Inter;line-height:1;color:#b9c4e4">Setiausaha Agung UMNO</div></div>'
    + '<div class="c" id="um-n" style="top:1262px"><span class="pill pw" style="font-size:54px;letter-spacing:0"><span id="um-k">1</span> PEMIMPIN</span></div>' + pill("um-r", "pr", 1262, "12 PEMIMPIN · RASMI", 54) + pill("um-a", "pw", 700, "UMNO", 100, "text-shadow:none;") + pill("um-b", "pr", 890, "PEMBANGKANG", 84),
js=pop("#um-a", L("umno", 38.0), 1.4) + pop("#um-b", L("umno", 38.46), 1.4) + out("#um-a,#um-b", L("umno", 39.42), .14) + rise("#um-c", L("umno", 39.62), 80, .36) + pop("#um-n", L("umno", 40.62), 1.3) + "".join(f'tl.set("#um-k",{{textContent:"{i+1}"}},{L("umno", 40.68 + i * .115)});\n' for i in range(12)) + bump("#um-n", L("umno", 41.98), 1.16) + out("#um-n", L("umno", 43.36), .08) + pop("#um-r", L("umno", 43.46), 1.5) + shake("#umno-cam", L("umno", 43.55), 10, 7))

# 09 PAS
S["pas"] = dict(css="", html='<div class="kick">PAS PULA GESA</div><div class="h" id="ps-h" style="top:372px;font-size:124px;letter-spacing:-5px">Segerakan<br>pilihan raya</div><div class="note" id="ps-n" style="top:1372px;color:#d5daee">Kenyataan PAS Perlis · Berita Harian, 21 Dis 2026</div>',
js=pop("#ps-h", L("pas", 44.95), 1.4) + bump("#ps-h", L("pas", 46.1), 1.06) + rise("#ps-n", .1, 20, .3))

# 10 TARIK: the chamber splits
S["tarik"] = dict(css="", html='<div class="kick">DUA PENDIRIAN</div>' + pill("tr-a", "pb", 384, "PM: KERAJAAN MASIH KUKUH", 46) + pill("tr-b", "pr", 500, "PEMBANGKANG: PULANGKAN MANDAT", 42) + '<div class="note" id="tr-n" style="top:1372px;color:#d5daee">Garis putih: majoriti mudah, 112 kerusi. Ilustrasi 3D.</div>',
js=pop("#tr-a", L("tarik", 47.75), 1.4) + rise("#tr-n", .15, 20, .25) + pop("#tr-b", L("tarik", 49.7), 1.45) + bump("#tr-b", L("tarik", 50.85), 1.05) + shake("#tarik-cam", L("tarik", 49.8), 8, 5))

# 11 PILIH: two dioramas (rendered by shots.js), frames and labels on top
def side(k, x, col, a, b): return (f'<div id="pl-{k}" style="position:absolute;left:{x}px;top:520px;width:480px;height:720px;border-radius:34px;border:7px solid {col};box-shadow:0 0 90px {col}77;background:linear-gradient(transparent 52%,rgba(4,7,18,.94) 80%)">'
    f'<div id="pl-{k}d" style="position:absolute;inset:-8px;border-radius:38px;background:#04060f"></div>'
    f'<div style="position:absolute;left:22px;top:20px;width:112px;height:112px;border-radius:50%;background:{col};text-align:center;font:900 70px Inter;line-height:112px;box-shadow:0 0 0 5px #fff">{k.upper()}</div>'
    f'<div style="position:absolute;left:0;right:0;bottom:92px;text-align:center;font:900 56px Inter;line-height:1.02;letter-spacing:-2px">{a}</div><div style="position:absolute;left:0;right:0;bottom:36px;text-align:center;font:700 30px Inter;line-height:1;color:#d5daee">{b}</div>'
    '</div>')
S["pilih"] = dict(css="", html='<div class="kick">GILIRAN KAU</div><div class="h" id="pl-h" style="top:372px;font-size:112px;letter-spacing:-5px">Kau tentukan</div>'
    + side("a", 50, BLUE, "Habiskan<br>penggal", "bagi kerajaan siapkan kerja") + side("b", 550, RED, "Bubar<br>sekarang", "bagi rakyat pilih semula")
    + '<div class="c" id="pl-k" style="top:1284px"><span class="pill pw" style="font-size:54px;letter-spacing:0;padding:28px 54px">A ATAU B? KOMEN ↓</span></div>',
js=pop("#pl-h", L("pilih", 51.8), 1.3) + f'tl.set("#pl-ad,#pl-bd",{{opacity:.72}},0);\ntl.to("#pl-ad",{{opacity:0,duration:.2}},{L("pilih", 52.85)});\n' + bump("#pl-a", L("pilih", 52.85), 1.04, .16)
   + f'tl.to("#pl-ad",{{opacity:.6,duration:.2}},{L("pilih", 54.95)});\ntl.to("#pl-bd",{{opacity:0,duration:.2}},{L("pilih", 55.15)});\n' + bump("#pl-b", L("pilih", 55.15), 1.04, .16) + f'tl.to("#pl-ad",{{opacity:0,duration:.2}},{L("pilih", 57.0)});\n'
   + pop("#pl-k", L("pilih", 57.05), 1.6) + f'tl.fromTo("#pl-k",{{y:0}},{{y:14,duration:.28,yoyo:true,repeat:5,ease:"sine.inOut",immediateRender:false}},{L("pilih", 57.5)});\n')

def scene_file(sid, dur, d):
    last, first = sid == SCENES[-1][0], sid == SCENES[0][0]
    cam = '' if first else f'tl.fromTo("#{sid}-cam",{{opacity:0,y:40,scale:.985}},{{opacity:1,y:0,scale:1,duration:.26,ease:"power2.out"}},0);\n'
    cam += f'tl.to("#{sid}-cam",{{scale:1.03,duration:{dur-0.3:.2f},ease:"none"}},0.28);\n'
    if not last: cam += f'tl.to("#{sid}-cam",{{opacity:0,duration:.14}},{dur-0.15:.3f});\n'
    return f"""<template>
<style>{BASE_CSS}{d['css']}</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-start="0" data-duration="{dur:.3f}">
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

# ---- captions: one centred line, words light up as spoken
W_ = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
FIX = {"didawa": "didakwa", "dilangkawi": "di Langkawi", "parliament.": "Parlimen.", "utusan": "Utusan", "agong": "Agong", "peletakkan": "peletakan", "Amno": "UMNO", "Ashraf": "Asyraf", "pasgesa": "PAS gesa", "buba": "bubar", "sekarang.": "sekarang?"}
for k, w in enumerate(W_):
    w["text"] = FIX.get(w["text"], w["text"])
    if w["text"] in ("Menteri", "Perdana") and 19 < w["start"] < 22: w["text"] = w["text"].lower()
    if w["text"] == "timbalan" and 32 < w["start"] < 33: w["text"] = "Timbalan"
    if w["text"] == "agong": w["text"] = "Agong"
KEY_RED = {"didakwa", "tolak", "bubar", "hilang", "keyakinan.", "rasmi", "disegerakan.", "desak", "Zahid", "12"}
KEY_BLUE = {"128", "kerusi.", "di Langkawi", "kekal", "kestabilan", "titah", "kukuh,", "penggal"}
color = lambda t: RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
LINES = """128 kerusi.|Itu angka sokongan yang didakwa|Perdana Menteri, Anwar Ibrahim,|petang tadi di Langkawi|masa tolak desakan|bubar Parlimen.|Menurut laporan|Utusan Malaysia dan Sinar Harian,|Anwar akhirnya jawab|persoalan ramai|lepas titah Agong semalam.|Kata Anwar, beliau junjung|titah Sultan Ibrahim|supaya menteri dan|timbalan menteri lain kekal|demi kestabilan|politik dan ekonomi.|Tapi untuk Ahmad Zahid Hamidi,|Anwar sahkan beliau|dah persembah nasihat|kepada Agong supaya terima|peletakan jawatan|Presiden UMNO itu|sebagai Timbalan Perdana Menteri|sebab Zahid sendiri|dah hantar surat|dan nyatakan hilang keyakinan.|Di pihak UMNO|dan pembangkang pula,|Asyraf Wajdi tegas|peletakan jawatan|12 pemimpin UMNO dah rasmi|sementara PAS gesa|pilihan raya umum|disegerakan.|PM kata kerajaan|masih kukuh,|pembangkang pula desak|pulangkan mandat.|Kalau kau yang tentukan,|biar kerajaan|habiskan penggal dulu|atau terus bubar|dan bagi rakyat|pilih sekarang?""".split("|")
groups, i = [], 0
for line in LINES:
    g = []
    while " ".join(w["text"] for w in g) != line:
        assert i < len(W_) and line.startswith(" ".join(w["text"] for w in g)), (line, [w["text"] for w in g]); g.append(W_[i]); i += 1
    groups.append(g)
assert i == len(W_)
cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    g0 = max(0.0, g[0]["start"] - .06); nxt = groups[gi+1][0]["start"] - .06 if gi + 1 < len(groups) else TOTAL - .05
    g1 = min(g[-1]["end"] + .6, nxt)
    cap_html.append(f'<div class="grp" id="cap-{gi}">' + "".join(f'<span class="w" id="cap-{gi}-{wi}">{w["text"]}{" " if wi + 1 < len(g) else ""}</span>' for wi, w in enumerate(g)) + '</div>')
    js = f'tl.set("#cap-{gi}",{{opacity:0}},0);tl.fromTo("#cap-{gi}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.12,ease:"power2.out"}},{g0:.3f});'
    for wi, w in enumerate(g):
        special = False
        js += f'tl.fromTo("#cap-{gi}-{wi}",{{color:"rgba(255,255,255,.4)"}},{{color:"{(None if special else color(w["text"])) or "#ffffff"}",duration:.08}},{max(g0, w["start"] - .03):.3f});'
    cap_js.append(js + f'tl.to("#cap-{gi}",{{opacity:0,duration:.08}},{g1 - .08:.3f});')
CAP = f"""<template>
<style>
#root {{ position:absolute; inset:0; }}
#root .grp {{ position:absolute; left:40px; right:40px; top:1448px; text-align:center; font:800 58px "Inter"; line-height:1.2; letter-spacing:-1px; text-shadow:0 3px 12px #000,0 0 40px #000; }}
#root .w {{ color:rgba(255,255,255,.4); white-space:pre; }}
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
hosts = "\n".join(f'  <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{du:.3f}" data-track-index="3" data-track-kind="graphics" data-width="1080" data-height="1920"></div>' for sid, st, du in SCENES)
RED_BEATS = [(3.3, .5), (5.9, 0), (7.9, .8), (9.3, 0), (24.6, .9), (27.0, .3), (33.6, .9), (37.4, 0), (43.4, .8), (46.9, 0), (49.0, .8), (51.4, .5)]
BLUE_BEATS = [(24.6, .4), (27.0, 1), (33.6, .4), (37.4, 1), (49.0, .6), (51.4, 1)]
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
#b-blue {{ left:-300px; top:240px; background:radial-gradient(circle,rgba(47,107,255,.4),transparent 62%); }}
#b-red {{ left:300px; top:360px; background:radial-gradient(circle,rgba(201,60,69,.5),transparent 62%); opacity:0; }}
#world {{ position:absolute; inset:0; }} #pins {{ position:absolute; inset:0; }} #gl,#sim {{ position:absolute; inset:0; width:1080px; height:1920px; display:block; }}
#shade {{ position:absolute; inset:0; background:linear-gradient(rgba(3,5,14,.88) 0,rgba(3,5,14,.35) 24%,rgba(3,5,14,0) 34%,rgba(3,5,14,0) 52%,rgba(3,5,14,.72) 72%,rgba(3,5,14,.96) 88%); }}
.mpin {{ position:absolute; width:0; height:0; }} .mpin i {{ position:absolute; border-radius:50%; }}
.mpin .dot {{ left:-12px; top:-12px; width:24px; height:24px; background:#fff; box-shadow:0 0 0 6px #2f6bff,0 0 30px #2f6bff; }} .mpin.red .dot {{ box-shadow:0 0 0 6px #e5484d,0 0 30px #e5484d; }}
.mpin .ring {{ left:-20px; top:-20px; width:40px; height:40px; border:3px solid #a9c2ff; }} .mpin.red .ring {{ border-color:#ff8a8d; }}
.mpin b {{ position:absolute; left:34px; top:-25px; font:900 31px "Inter"; line-height:50px; letter-spacing:2px; color:#fff; white-space:nowrap; background:rgba(5,8,20,.86); padding:0 18px; border-radius:12px; }}
.mpin.below b {{ left:-300px; width:600px; top:44px; text-align:center; background:none; font-size:46px; letter-spacing:2px; text-shadow:0 3px 14px #000,0 0 30px #000,0 0 30px #000; }}
#vig {{ position:absolute; inset:0; background:radial-gradient(ellipse 80% 62% at 50% 45%,transparent 55%,rgba(0,0,0,.55)); }}
#topbar {{ position:absolute; left:64px; top:236px; font:900 28px "Inter"; line-height:1; letter-spacing:4px; color:#a3abc4; z-index:12; }}
#topbar i {{ display:inline-block; width:14px; height:14px; border-radius:50%; background:#e5484d; margin-right:14px; vertical-align:2px; }}
#clk {{ position:absolute; right:56px; top:220px; font:900 28px "Inter"; line-height:1; letter-spacing:2px; color:#fff; padding:14px 22px; border-radius:60px; z-index:12; white-space:nowrap; background:linear-gradient(90deg,rgba(47,107,255,.55),rgba(229,72,77,.55)); border:2px solid rgba(255,255,255,.5); }}
#captions {{ z-index:15; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bg" data-layout-ignore></div>
  <div id="grid" data-layout-ignore></div>
  <div class="blob" id="b-blue" data-layout-ignore></div>
  <div class="blob" id="b-red" data-layout-ignore></div>
  <div id="world" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-track-kind="graphics" data-layout-ignore>
    <canvas id="gl" width="1080" height="1920"></canvas><canvas id="sim" width="1080" height="1920"></canvas><div id="shade"></div><div id="pins"></div>
  </div>
  <div id="vig" data-layout-ignore></div>
  <div id="topbar"><i></i>PARLIMEN · ISU SEMASA</div>
  <div id="clk">BUBAR ATAU KEKAL?</div>
{hosts}
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="4" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <audio id="vo" class="clip" src="assets/voiceover.mp3" data-start="0" data-duration="{VO_LEN}" data-track-index="5" data-volume="1"></audio>
  <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="6" data-volume="0.5"></audio>
</div>
<script>
window.__hf = window.__hf || {{}}; window.__hf.buildReady = window.__hf.buildReady || {{}};
window.__hf.buildReady["world"] = new Promise((r) => (window.__resolveWorld = r));
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#b-blue",{{x:0,y:0}},{{x:200,y:-100,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
tl.fromTo("#b-red",{{x:0,y:0}},{{x:-160,y:140,duration:{TOTAL/4:.2f},yoyo:true,repeat:3,ease:"sine.inOut"}},0);
tl.set("#b-red",{{opacity:.55}},0); tl.set("#b-blue",{{opacity:1}},0);
{chr(10).join(f'tl.to("#b-red",{{opacity:{o},duration:.35}},{t});' for t, o in RED_BEATS)}
{chr(10).join(f'tl.to("#b-blue",{{opacity:{o},duration:.35}},{t});' for t, o in BLUE_BEATS)}
tl.set("#clk",{{opacity:1,scale:1}},0);
tl.to("#clk",{{scale:1.12,duration:.16,yoyo:true,repeat:1}},8.2);
window.__timelines["main"] = tl;
</script>
<script type="module" src="assets/world.js"></script>
</body>
</html>
"""
for sid, st, du in SCENES: open(os.path.join(ROOT, "compositions", f"{sid}.html"), "w").write(scene_file(sid, du, S[sid]))
open(os.path.join(ROOT, "compositions", "captions.html"), "w").write(CAP)
open(os.path.join(ROOT, "index.html"), "w").write(INDEX)
# clean plate: same film without the captions host (final = plate + transparent captions layer, see tools/composite.sh)
open(os.path.join(ROOT, "layers", "plate.html"), "w").write("\n".join(l for l in INDEX.split("\n") if 'id="captions"' not in l))
print("ok", len(groups), "caption lines; longest", max(len(l) for l in LINES))
# captions-only film (transparent): render a copy of the project whose index.html is captions.html, with --format mov
open(os.path.join(ROOT, "layers", "captions.html"), "w").write(f"""<!doctype html>
<html lang="ms"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" /><script src="assets/lib/gsap.min.js"></script>
<style>*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;overflow:hidden;background:transparent}} #root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"Inter",sans-serif}}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-width="1080" data-height="1920"></div>
</div><script>window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = gsap.timeline({{ paused: true }});</script></body></html>
""")
