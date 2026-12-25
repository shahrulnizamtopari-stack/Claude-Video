#!/usr/bin/env python3
"""Build index.html + compositions/*.html for ecrl-stesen-video ("Stesen KT, Tapi Bukan Di KT"): MERAH BIRU cards over a
satellite map and a 3D ECRL simulation. Helpers from mufti-video/tools/build.py. 3D and map timing: assets/{shots,world}.js."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN, TOTAL = 54.16, 56.0
CUT = [("hook", 0), ("nama", 5.16), ("kenapa", 12.80), ("kos", 13.86), ("laluan", 18.84), ("lapan", 22.28), ("exco", 28.04), ("tengah", 32.86),
       ("maju", 37.30), ("sampai", 40.38), ("sadai", 42.04), ("pilih", 46.66)]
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

# 01 HOOK: 3D train pulls in; frame 0 is complete (ticket + train) so it works as the thumbnail
S["hook"] = dict(css="", html='<div class="kick" id="hk-k">STESEN ECRL TERENGGANU</div>'
    '<div id="hk-t" style="position:absolute;left:90px;top:392px;width:900px;height:250px;border-radius:30px;background:#eef0ff;color:#0a0f1f;box-shadow:0 30px 90px rgba(0,0,0,.6);transform:rotate(-3deg)">'
    f'<div style="position:absolute;left:0;top:0;bottom:0;width:26px;border-radius:30px 0 0 30px;background:{BLUE}"></div>'
    '<div style="position:absolute;left:64px;top:36px;font:900 28px Inter;line-height:1;letter-spacing:5px;color:#5b6582">TIKET ECRL · DESTINASI</div>'
    '<div style="position:absolute;left:62px;top:84px;font:900 88px Inter;line-height:.98;letter-spacing:-4px;white-space:nowrap">KUALA</div><div style="position:absolute;left:62px;top:160px;font:900 88px Inter;line-height:.98;letter-spacing:-4px">TERENGGANU</div>'
    '<svg style="position:absolute;right:0;top:0" width="190" height="250"><path d="M8 14V236" stroke="#9aa6c8" stroke-width="5" stroke-dasharray="4 14" stroke-linecap="round"/>'
    + "".join(f'<rect x="{48 + x}" y="44" width="{w}" height="162" fill="#0a0f1f"/>' for x, w in [(0,8),(14,4),(24,10),(42,5),(53,9),(70,4),(80,12),(98,6)]) + '</svg></div>'
    f'<div id="hk-q" style="position:absolute;left:690px;top:800px;width:170px;height:130px;border-radius:40px 40px 40px 8px;background:{RED};text-align:center;font:900 84px Inter;line-height:130px;box-shadow:0 0 60px rgba(229,72,77,.6)">?!</div>',
js=out("#hk-k", 2.1) + bump("#hk-t", .95, 1.07, .16) + f'tl.to("#hk-t",{{x:-1150,rotation:-14,duration:.42,ease:"power3.in"}},2.02);\n' + pop("#hk-q", 4.82, 1.9, .22) + shake("#hook-cam", 4.72, 10, 5))

# 02 NAMA: the pin sits on the city, then runs 23 km inland
S["nama"] = dict(css="", html='<div class="kick">NAMA ATAU LOKASI SEBENAR?</div>'
    f'<div class="c" id="nm-a" style="top:384px"><span class="pill pb" style="font-size:42px">NAMA: KUALA TERENGGANU</span></div>'
    f'<div class="c" id="nm-b" style="top:384px"><span class="pill pr" style="font-size:42px">LOKASI: DAERAH MARANG</span></div>'
    '<div id="nm-k" style="position:absolute;left:660px;top:742px;width:380px;text-align:center;text-shadow:0 4px 40px #000,0 0 20px #000"><div style="font:900 190px Inter;line-height:1;letter-spacing:-10px"><span id="nm-c">0</span></div><div style="font:900 52px Inter;line-height:1.1;letter-spacing:3px">KM</div><div style="font:700 30px Inter;line-height:1.3;color:#d5daee;margin-top:8px">lebih kurang,<br>dari bandar</div></div>',
js=pop("#nm-a", L("nama", 6.05), 1.4) + out("#nm-a", L("nama", 7.5)) + pop("#nm-b", L("nama", 8.9), 1.5) + pop("#nm-k", L("nama", 10.1), 1.3) + count_js("#nm-c", 0, 23, L("nama", 10.15), .95, "Math.round(v)") + bump("#nm-k", L("nama", 11.12), 1.14))

S["kenapa"] = dict(css="", html='<div class="h" id="kn-h" style="top:380px;font-size:150px;letter-spacing:-6px">Kenapa jauh<br>sangat?</div>', js=pop("#kn-h", .06, 1.5, .24) + bump("#kn-h", L("kenapa", 13.25), 1.06, .12))

# 04 KOS: train on the viaduct; the renegotiated bill
S["kos"] = dict(css="", html='<div class="kick">RUNDINGAN SEMULA</div><div class="c" id="ks-y" style="top:364px;font:900 230px Inter;line-height:1;letter-spacing:-10px;text-shadow:0 6px 50px rgba(0,0,0,.7)">2019</div>'
    '<div class="c" id="ks-p" style="top:610px"><span class="pill pw" style="font-size:40px">PROJEK DIRUNDING SEMULA</span></div>'
    f'<div class="c" id="ks-n" style="top:374px;font:900 190px Inter;line-height:1;letter-spacing:-9px;text-shadow:0 6px 50px rgba(0,0,0,.8)"><span style="font-size:90px;letter-spacing:-2px">RM</span><span id="ks-c">65.5</span></div><div class="c" id="ks-b" style="top:570px;font:900 54px Inter;line-height:1;letter-spacing:8px;text-shadow:0 2px 20px #000">BILION</div>'
    '<div class="note" id="ks-s" style="top:1372px;color:#d5daee">Dari RM65.5 bilion. Sumber: Pejabat Perdana Menteri, April 2019</div>',
js=pop("#ks-y", L("kos", 14.2), 1.7) + pop("#ks-p", L("kos", 16.25), 1.4) + out("#ks-y", L("kos", 17.45)) + f'tl.to("#ks-p",{{y:70,duration:.3,ease:"power3.out"}},{L("kos", 17.5)});\n' + pop("#ks-n", L("kos", 17.52), 1.3) + rise("#ks-b", L("kos", 17.56), 30, .3)
   + count_js("#ks-c", 65.5, 44, L("kos", 17.82), .7, 'v.toFixed(v<44.05?0:1)', "power2.inOut") + f'tl.fromTo("#ks-n",{{color:"{RED}"}},{{color:"#ffffff",duration:.3,immediateRender:false}},{L("kos", 18.3)});\n' + bump("#ks-n", L("kos", 18.5), 1.08, .1) + rise("#ks-s", L("kos", 17.6), 20, .3))

# 05 LALUAN
S["laluan"] = dict(css="", html='<div class="kick">LALUAN DI TERENGGANU</div><div class="c" id="ll-a" style="top:384px"><span class="pill pr" style="font-size:42px">ASAL: MENGHALA KE PANTAI</span></div>'
    '<div class="c" id="ll-b" style="top:384px"><span class="pill pb" style="font-size:42px">BARU: DITOLAK KE DALAM</span></div><div class="note" id="ll-n" style="top:1372px;color:#d5daee">Lakaran sahaja, bukan jajaran tepat</div>',
js=pop("#ll-a", L("laluan", 19.2), 1.4) + out("#ll-a", L("laluan", 20.85), .1) + pop("#ll-b", L("laluan", 20.96), 1.5) + rise("#ll-n", .1, 20, .3))

# 06 LAPAN: 3D table, eight stops lose two
S["lapan"] = dict(css="", html='<div class="kick">STESEN DI TERENGGANU</div><div id="lp-w" style="position:absolute;left:62px;top:372px;width:470px;text-shadow:0 4px 40px #000"><span id="lp-c" style="display:inline-block;font:900 250px Inter;line-height:.95;letter-spacing:-12px">1</span><span id="lp-r" style="position:absolute;left:182px;top:52px;font:900 40px Inter;line-height:1.15;letter-spacing:0"><span id="lp-l1">stesen<br>dirancang</span></span><span id="lp-r2" style="position:absolute;left:182px;top:52px;font:900 40px Inter;line-height:1.15">stesen<br>je tinggal</span></div>'
    '<div class="c" id="lp-p" style="left:776px;right:auto;width:270px;top:640px"><span class="pill pr" style="font-size:38px;line-height:1.2;letter-spacing:0;border-radius:30px;padding:22px 24px">DUA<br>DIPOTONG</span></div>',
js="".join(f'tl.set("#lp-c",{{textContent:"{i+1}"}},{L("lapan", 22.55 + i * .29)});\n' for i in range(8)) + bump("#lp-c", L("lapan", 24.8), 1.2) + pop("#lp-p", L("lapan", 26.26), 1.5) + shake("#lapan-cam", L("lapan", 26.3), 12, 7)
   + f'tl.set("#lp-c",{{textContent:"7",color:"{RED}"}},{L("lapan", 26.6)});tl.set("#lp-c",{{textContent:"6"}},{L("lapan", 27.0)});\ntl.set("#lp-c",{{color:"#eef0ff"}},{L("lapan", 27.46)});\n' + bump("#lp-c", L("lapan", 27.48), 1.25)
   + hide("#lp-r2") + out("#lp-r", L("lapan", 26.5), .1) + f'tl.to("#lp-r2",{{opacity:1,duration:.12}},{L("lapan", 27.44)});\n')

# 07 EXCO: the state's own words, 2020
S["exco"] = dict(css="", html='<div class="kick">PENJELASAN KERAJAAN NEGERI</div><div class="c" id="ex-y" style="top:362px;font:900 210px Inter;line-height:1;letter-spacing:-9px;text-shadow:0 6px 50px rgba(0,0,0,.7)">2020</div>'
    '<div class="glass" id="ex-c" style="left:64px;top:606px;width:952px;height:560px;background:rgba(10,14,28,.92);border-color:rgba(255,255,255,.32)">'
    f'<svg style="position:absolute;left:44px;top:44px" width="116" height="116" viewBox="0 0 116 116"><circle cx="58" cy="58" r="58" fill="{BLUE}"/><path d="M58 26a17 17 0 0 1 17 17v14a17 17 0 0 1-34 0V43a17 17 0 0 1 17-17zM30 56a28 28 0 0 0 56 0M58 84v13" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/></svg>'
    '<div style="position:absolute;left:190px;top:50px;font:900 48px Inter;line-height:1;letter-spacing:-1.5px">Dr Mamad Puteh</div><div style="position:absolute;left:192px;top:114px;font:700 32px Inter;line-height:1.2;color:#b9c4e4">Exco Infrastruktur Terengganu ketika itu</div>'
    f'<div style="position:absolute;left:44px;right:40px;top:208px;font:900 54px Inter;line-height:1.24;letter-spacing:-1.5px">“Perancangan kita meletakkan stesen kereta api di <span id="ex-k" style="background:linear-gradient({BLUE},{BLUE}) no-repeat 0 0/0% 100%;padding:0 12px;border-radius:8px;white-space:nowrap">Durian Guling</span> ini…”</div>'
    '<div style="position:absolute;left:44px;bottom:42px;font:700 30px Inter;line-height:1;color:#a3abc4">Petikan ucapan · TRDI, 11 September 2020</div></div>',
js=pop("#ex-y", L("exco", 28.28), 1.7) + rise("#ex-c", L("exco", 29.2), 130, .5) + bump("#ex-c", L("exco", 30.25), 1.03) + f'tl.fromTo("#ex-k",{{backgroundSize:"0% 100%"}},{{backgroundSize:"100% 100%",duration:.55,ease:"power1.inOut"}},{L("exco", 31.8)});\n')

S["tengah"] = dict(css="", html='<div class="kick">KENAPA DURIAN GULING</div><div class="h" id="tg-h" style="top:376px;font-size:112px">Di tengah-tengah</div>', js=pop("#tg-h", L("tengah", 33.42), 1.4))

# 09 MAJU: 3D plan blocks rise around the station
S["maju"] = dict(css="", html='<div class="kick">HARAPANNYA</div><div class="h" id="mj-h" style="top:376px;font-size:112px">Kampung naik<br>membangun</div><div class="note" id="mj-n" style="top:1372px;color:#d5daee">Ilustrasi 3D, bukan pelan rasmi</div>', js=pop("#mj-h", L("maju", 38.45), 1.35) + bump("#mj-h", L("maju", 39.4), 1.06) + rise("#mj-n", .1, 20, .3))
S["sampai"] = dict(css="", html='<div class="kick">MULA BEROPERASI</div><div class="h" id="sp-h" style="top:376px;font-size:138px;letter-spacing:-6px">12 Dis 2026</div>', js=pop("#sp-h", L("sampai", 40.78), 1.45) + bump("#sp-h", L("sampai", 41.32), 1.06))

# 11 SADAI: passengers on an empty kerb
S["sadai"] = dict(css="", html='<div class="kick">HARI KEDUA · 13 DIS 2026</div><div class="h" id="sd-h" style="top:372px;font-size:132px;letter-spacing:-5px">Tersadai?</div><div class="c" id="sd-d" style="top:534px"><span class="pill pr" style="font-size:40px">DAKWAAN PENUMPANG</span></div>'
    f'<div class="glass" id="sd-p" style="left:110px;top:1216px;width:860px;height:142px;background:rgba(10,14,28,.94);border-color:rgba(255,255,255,.3)"><svg style="position:absolute;left:36px;top:31px" width="80" height="80" viewBox="0 0 80 80"><circle cx="40" cy="40" r="32" fill="none" stroke="rgba(255,255,255,.18)" stroke-width="10"/><path id="sd-s" d="M40 8a32 32 0 0 1 32 32" fill="none" stroke="{BLUE2}" stroke-width="10" stroke-linecap="round"/></svg>'
    '<div style="position:absolute;left:150px;top:32px;font:900 46px Inter;line-height:1;letter-spacing:-1px">Mencari pemandu…</div><div style="position:absolute;left:152px;top:90px;font:700 28px Inter;line-height:1;color:#a3abc4">Ilustrasi aplikasi e-hailing</div></div>'
    '<div class="note" id="sd-n" style="top:1376px;color:#d5daee">Hantaran Threads, dilaporkan Kosmo! 13 Dis 2026</div>',
js=pop("#sd-d", L("sadai", 44.18), 1.5) + pop("#sd-h", L("sadai", 44.7), 1.4) + rise("#sd-p", L("sadai", 45.5), 80, .35) + f'tl.fromTo("#sd-s",{{rotation:0,svgOrigin:"40 40"}},{{rotation:900,duration:4.6,ease:"none"}},0);\n' + rise("#sd-n", .3, 20, .3))

# 12 PILIH: two dioramas (rendered by shots.js), frames and labels on top
def side(k, x, col, a, b): return (f'<div id="pl-{k}" style="position:absolute;left:{x}px;top:520px;width:480px;height:720px;border-radius:34px;border:7px solid {col};box-shadow:0 0 90px {col}77;background:linear-gradient(transparent 52%,rgba(4,7,18,.94) 80%)">'
    f'<div style="position:absolute;left:22px;top:20px;width:112px;height:112px;border-radius:50%;background:{col};text-align:center;font:900 70px Inter;line-height:112px;box-shadow:0 0 0 5px #fff">{k.upper()}</div>'
    f'<div style="position:absolute;left:0;right:0;bottom:92px;text-align:center;font:900 56px Inter;line-height:1.02;letter-spacing:-2px">{a}</div><div style="position:absolute;left:0;right:0;bottom:36px;text-align:center;font:700 31px Inter;line-height:1;color:#d5daee">{b}</div>'
    f'<div id="pl-{k}d" style="position:absolute;inset:-8px;border-radius:38px;background:#04060f"></div></div>')
S["pilih"] = dict(css="", html='<div class="kick">GILIRAN KAU</div><div class="h" id="pl-h" style="top:372px;font-size:108px;letter-spacing:-5px">Stesen patut…</div>'
    + side("a", 50, BLUE, "Dekat<br>bandar", "senang semua orang") + side("b", 550, RED, "Biar di<br>kampung", "kampung pun maju")
    + '<div class="c" id="pl-k" style="top:1284px"><span class="pill pw" style="font-size:54px;letter-spacing:0;padding:28px 54px">A ATAU B? KOMEN ↓</span></div>',
js=pop("#pl-h", L("pilih", 47.05), 1.3) + f'tl.set("#pl-ad,#pl-bd",{{opacity:.72}},0);\ntl.to("#pl-ad",{{opacity:0,duration:.2}},{L("pilih", 47.9)});\n' + bump("#pl-a", L("pilih", 47.9), 1.04, .16)
   + f'tl.to("#pl-ad",{{opacity:.6,duration:.2}},{L("pilih", 50.35)});\ntl.to("#pl-bd",{{opacity:0,duration:.2}},{L("pilih", 50.6)});\n' + bump("#pl-b", L("pilih", 50.6), 1.04, .16) + f'tl.to("#pl-ad",{{opacity:0,duration:.2}},{L("pilih", 53.4)});\n'
   + pop("#pl-k", L("pilih", 53.45), 1.6) + f'tl.fromTo("#pl-k",{{y:0}},{{y:14,duration:.28,yoyo:true,repeat:5,ease:"sine.inOut",immediateRender:false}},{L("pilih", 53.9)});\n')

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
FIX = {"dimarang.": "di Marang.", "Gulling.": "Guling.", "project": "projek", "Bandar.": "bandar.", "Bandar,": "bandar,", "grab.": "Grab.", "orang.": "orang?", "8": "lapan", "6": "enam", "Kampung,": "kampung,", "tersadai.": "tersadai,", "Susah": "susah"}
for k, w in enumerate(W_):
    w["text"] = FIX.get(w["text"], w["text"])
    if w["text"] == "Kampung" and k > 60: w["text"] = "kampung"
KEY_RED = {"di Marang.", "jauh", "pantai", "dipotong,", "enam", "didakwa", "tersadai,", "kampung,"}
KEY_BLUE = {"Kuala", "Terengganu.", "23", "km", "2019,", "2020,", "lapan", "dalam.", "tengah-tengah,", "membangun.", "bandar,"}
color = lambda t: RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
LINES = """Kau beli tiket|ke Kuala Terengganu.|Tapi bila turun tren,|kau sebenarnya di Marang.|Nama stesen|Kuala Terengganu.|Lokasinya Kampung Durian Guling.|Lebih kurang 23 km|dari bandar.|Kenapa jauh sangat?|Tahun 2019,|projek ECRL dirunding semula|untuk kurangkan kos.|Laluan asal yang|menghala ke pantai|ditolak ke dalam.|Terengganu pula,|asalnya dirancang|dapat lapan stesen.|Lepas tu dipotong,|tinggal enam je.|Tahun 2020,|Exco Terengganu sendiri|jelaskan kenapa|Durian Guling.|Sebab ia di tengah-tengah,|antara Kuala Terengganu|dan Hulu Terengganu.|Harapannya, kawasan kampung ini|naik membangun.|Sekarang tren dah sampai.|Tapi hari kedua je,|ada penumpang|didakwa tersadai,|susah dapat Grab.|Jadi, stesen patut|dekat bandar,|supaya senang semua orang?|Atau biar di kampung,|supaya orang kampung pun|dapat merasa maju?|Kau pilih mana?""".split("|")
W_[-4]["text"] = "maju?"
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
RED_BEATS = [(4.6, .8), (5.4, 0), (12.8, .5), (14.0, 0), (19.0, .5), (21.0, 0), (26.2, .8), (27.9, 0), (42.1, .7), (46.6, .5)]
BLUE_BEATS = [(26.2, .4), (27.9, 1), (42.1, .4), (46.6, 1)]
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
  <div id="topbar"><i></i>ECRL · ISU SEMASA</div>
  <div id="clk">KT ATAU MARANG?</div>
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
tl.to("#clk",{{scale:1.12,duration:.16,yoyo:true,repeat:1}},4.75);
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
