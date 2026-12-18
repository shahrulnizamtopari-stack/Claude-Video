#!/usr/bin/env python3
"""Build index.html + compositions/*.html for calon-pm-finalboss-video ("PILIH CALON · FINAL BOSS", versus / fighting-game look).

All beat times are absolute VO times from assets/transcript.json; each scene converts them to local time.
Captions use the script text (assets/script.txt), timed by aligning it to the transcript.
Also writes assets/sfx_events.json for tools/make_sfx.py.
"""
import json, os, re, difflib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_DUR = 48.274
TOTAL = 50.8
SCENES = [  # id, start, end
    ("hook", 0.0, 7.9), ("bn", 7.9, 17.6), ("pn", 17.6, 24.2), ("ph", 24.2, 32.5),
    ("twist", 32.5, 42.6), ("cta", 42.6, TOTAL),
]
START = {s: a for s, a, _ in SCENES}
SFX = []  # (kind, abs time)
def sfx(kind, t): SFX.append((kind, round(t, 3)))

GOLD, CYAN, RED, BLUE = "#ffc83d", "#4fd8ff", "#ff2d55", "#2f7bff"
PH = "assets/photos/"

BASE_CSS = r"""
#root { position:absolute; inset:0; color:#f4f6ff; font-family:"Inter",sans-serif; }
#root .hud { position:absolute; left:64px; right:64px; top:196px; height:36px; font:700 28px "JetBrains Mono",monospace; letter-spacing:3px; color:#7c86a8; }
#root .hud .l { position:absolute; left:0; top:0; }
#root .hud .r { position:absolute; right:0; top:0; color:#ffc83d; }
#root .k { font-family:"Inter",sans-serif; font-weight:900; font-style:italic; text-transform:uppercase; letter-spacing:-3px; line-height:.9; }
#root .mono { font-family:"JetBrains Mono",monospace; font-weight:700; }
#root .ph { position:absolute; left:0; right:0; bottom:830px; height:720px; }
#root .ph img { position:absolute; left:50%; bottom:0; height:100%; margin-left:-50%; width:100%; object-fit:contain; object-position:50% 100%; }
#root .num { position:absolute; right:40px; top:300px; font:900 italic 420px "Inter"; color:transparent; -webkit-text-stroke:5px rgba(255,255,255,.16); line-height:.8; letter-spacing:-10px; }
#root .plate { position:absolute; left:40px; right:120px; top:1030px; height:235px; }
#root .plate .sk { position:absolute; inset:0; background:linear-gradient(90deg,rgba(10,13,31,.97),rgba(10,13,31,.78)); border-left:14px solid #4fd8ff; transform:skewX(-8deg); }
#root .plate .in { position:absolute; left:46px; right:30px; top:22px; }
#root .plate .nm { font-size:92px; }
#root .plate .role { font:700 28px "JetBrains Mono"; letter-spacing:2px; color:#ffc83d; margin-top:12px; white-space:nowrap; }
#root .stat { position:relative; height:34px; margin-top:12px; font:700 28px "JetBrains Mono"; color:#9aa3c4; }
#root .stat .lb { position:absolute; left:0; top:0; width:250px; }
#root .stat .bar { position:absolute; left:255px; right:10px; top:6px; height:22px; background:#1b2140; }
#root .stat .bar .mk { position:absolute; top:-8px; bottom:-8px; width:5px; margin-left:-2px; background:#fff; box-shadow:0 0 10px #fff; }
#root .stat .bar i { position:absolute; left:0; top:0; bottom:0; display:block; transform-origin:0 50%; }
#root .tapi { position:absolute; left:40px; right:120px; top:1290px; }
#root .tapi .bg { position:absolute; inset:0; background:#ff2d55; transform:rotate(-3deg); box-shadow:0 20px 70px rgba(255,45,85,.5); }
#root .tapi .tx { position:relative; padding:16px 26px 24px 34px; transform:rotate(-3deg); }
#root .tapi .t { font:900 italic 32px "Inter"; letter-spacing:6px; color:#ffffff; }
#root .tapi .m { font:900 italic 52px "Inter"; text-transform:uppercase; line-height:1; margin-top:6px; letter-spacing:-1.5px; }
#root .tapi .s { font:700 28px "JetBrains Mono"; margin-top:8px; color:#fff; }
#root .stamp { position:absolute; font:900 70px "Inter"; letter-spacing:6px; color:#ff2d55; border:10px solid #ff2d55; padding:14px 30px; border-radius:16px; background:rgba(10,6,12,.55); white-space:nowrap; }
#root .chip { position:absolute; font:700 30px "JetBrains Mono"; letter-spacing:2px; padding:12px 20px; border:3px solid currentColor; background:rgba(10,13,31,.85); white-space:nowrap; }
"""

S = {}

def local(sid, t): return round(t - START[sid], 3)
GREEN = "#2ecc71"
PURPLE = "#b06bff"

# ---------------------------------------------------------------- versus fighter card
def fighter(sid, n, tag, img, name, role, t_name, t_role, chips, tapi_t, tapi_m, tapi_s, tapi_s_t, hp_to,
            plate_col=CYAN, left_in=False, stamp=None, name_size=92, extra_html="", extra_js=""):
    L = lambda t: local(sid, t)
    dur = SCENES[[s for s, _, _ in SCENES].index(sid)][2] - START[sid]
    chip_html = "".join(f'<div class="chip" id="{sid}-c{i}" style="left:60px;top:{740 + i*90}px;color:{c}">{txt}</div>'
                        for i, (txt, c, _) in enumerate(chips))
    st_html = (f'<div id="{sid}-stamp" style="position:absolute;right:70px;top:500px" data-layout-allow-overlap>'
               f'<div class="stamp" style="position:relative;font-size:56px">{stamp[0]}</div></div>') if stamp else ""
    html = f"""
<div class="hud"><span class="l">ROUND {n} · WAKIL {tag}</span><span class="r" id="{sid}-hr">HP <span id="{sid}-hv">100</span>%</span></div>
<div class="num" id="{sid}-num" data-layout-ignore>{tag}</div>
<div class="ph" id="{sid}-ph" data-layout-allow-overlap><img id="{sid}-img" src="{PH}{img}-cut.png" alt=""></div>
<div class="k" id="{sid}-rd" style="position:absolute;left:0;right:0;top:560px;text-align:center;font-size:170px;color:#ffc83d;text-shadow:0 10px 0 #000,0 0 60px rgba(0,0,0,.8)" data-layout-allow-overlap>ROUND {n}</div>
{chip_html}{st_html}
<div class="plate" id="{sid}-plate" data-layout-allow-overlap><div class="sk" style="border-color:{plate_col}"></div><div class="in">
 <div class="k nm" style="font-size:{name_size}px">{name}</div><div class="role" id="{sid}-role">{role}</div>
 <div class="stat" id="{sid}-st"><span class="lb">HP · {tag}</span><span class="bar"><i id="{sid}-hp" style="width:100%;background:{GREEN}"></i></span></div></div></div>
<div class="tapi" id="{sid}-tapi" data-layout-allow-overlap><div class="bg"></div><div class="tx"><div class="t">TAPI…</div><div class="m">{tapi_m}</div><div class="s" id="{sid}-ts">{tapi_s}</div></div></div>
{extra_html}
"""
    dx = -900 if left_in else 900
    js = [
        f'tl.fromTo("#{sid}-rd",{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},0.05);',
        f'tl.to("#{sid}-rd",{{opacity:0,scale:.8,duration:.2}},{max(0.9, L(t_name) + 0.2):.3f});',
        f'tl.fromTo("#{sid}-num",{{opacity:0,x:120}},{{opacity:1,x:0,duration:.5,ease:"power3.out"}},0.05);',
        f'tl.fromTo("#{sid}-ph",{{x:{dx},opacity:0}},{{x:0,opacity:1,duration:.45,ease:"power4.out"}},0.0);',
        f'tl.fromTo("#{sid}-ph",{{scale:1}},{{scale:1.05,duration:{dur - 0.45:.2f},ease:"none"}},0.45);',
        f'tl.fromTo("#{sid}-plate",{{x:-1000}},{{x:0,duration:.4,ease:"power4.out"}},{L(t_name)-0.05});',
        f'tl.fromTo("#{sid}-role",{{opacity:0}},{{opacity:1,duration:.2}},{L(t_role)});',
        f'tl.fromTo("#{sid}-st",{{opacity:0}},{{opacity:1,duration:.15}},{L(t_name)+0.2});',
        f'tl.fromTo("#{sid}-hp",{{scaleX:0}},{{scaleX:1,duration:.5,ease:"power2.out"}},{L(t_name)+0.3});',
        # TAPI: card slams, HP drops
        f'tl.fromTo("#{sid}-tapi",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:.22,ease:"power4.out"}},{L(tapi_t)});',
        f'tl.to("#{sid}-tapi",{{x:12,duration:.04,yoyo:true,repeat:5,ease:"none"}},{L(tapi_t)+0.2});',
        f'tl.to("#{sid}-hp",{{scaleX:{hp_to/100:.2f},backgroundColor:"{RED}",duration:.35,ease:"power3.in"}},{L(tapi_t)+0.05});',
        f'tl.to("#{sid}-ph",{{x:-14,duration:.04,yoyo:true,repeat:5,ease:"none"}},{L(tapi_t)+0.05});',
        f'tl.to("#{sid}-hr",{{color:"{RED}",duration:.1}},{L(tapi_t)+0.05});',
        f'const H{sid}={{v:100}};const he{sid}=document.getElementById("{sid}-hv");'
        f'tl.fromTo(H{sid},{{v:100}},{{v:{hp_to},duration:.4,ease:"power3.in",onUpdate:()=>{{he{sid}.textContent=Math.round(H{sid}.v);}}}},{L(tapi_t)+0.05});',
    ]
    if tapi_s_t is not None:
        js.append(f'tl.fromTo("#{sid}-ts",{{opacity:0}},{{opacity:1,duration:.15}},{L(tapi_s_t)});')
        sfx("blip", tapi_s_t)
    for i, (_, _, t) in enumerate(chips):
        js.append(f'tl.fromTo("#{sid}-c{i}",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.2,ease:"power3.out"}},{L(t)});')
        sfx("fill", t)
    if stamp:
        js.append(f'tl.fromTo("#{sid}-stamp",{{opacity:0,scale:1.8,rotation:-8}},{{opacity:1,scale:1,rotation:-8,duration:.22,ease:"power4.out"}},{L(stamp[1])});')
        sfx("stamp", stamp[1])
    sfx("whoosh", START[sid]); sfx("count", START[sid] + 0.05); sfx("slam", t_name - 0.05); sfx("fill", t_name + 0.3)
    sfx("impact", tapi_t); sfx("error", tapi_t + 0.1)
    js.append(extra_js)
    return dict(css="", html=html, js="\n".join(js))

# ---------------------------------------------------------------- 1 HOOK
ROSTER = [("zahid", "BN", "#2f7bff"), ("samsuri", "PN", "#2ecc71"), ("anwar", "PH", "#ff2d55")]
slots = "".join(
    f'<div class="slot" id="hook-s{i}" style="left:{i*245}px"><div class="sk" style="border-color:{c}"></div><img src="{PH}{k}-sil.png" alt="" id="hook-i{i}">'
    f'<span class="n" style="color:{c}">{tg}</span></div>'
    for i, (k, tg, c) in enumerate(ROSTER))
S["hook"] = dict(css=r"""
#hook-pick { position:absolute; left:0; right:0; top:440px; text-align:center; font:700 38px "JetBrains Mono"; letter-spacing:14px; color:#4fd8ff; }
#hook-t { position:absolute; left:0; right:0; top:500px; text-align:center; font-size:200px; letter-spacing:-8px; color:#fff; }
#hook-t2 { position:absolute; left:0; right:0; top:680px; text-align:center; font-size:200px; letter-spacing:-8px; color:#ff2d55; }
#hook-bub { position:absolute; left:60px; right:60px; top:890px; text-align:center; font:700 34px "JetBrains Mono"; letter-spacing:2px; color:#ffc83d; white-space:nowrap; }
#hook-ro { position:absolute; left:60px; width:960px; top:980px; height:300px; }
#root .slot { position:absolute; top:0; width:225px; height:300px; overflow:hidden; }
#root .slot .sk { position:absolute; inset:0; border:5px solid #2b3466; background:#11163a; transform:skewX(-8deg); }
#root .slot img { position:absolute; left:-20px; top:24px; width:265px; height:360px; object-fit:cover; object-position:50% 0; }
#root .slot .n { position:absolute; left:16px; bottom:8px; font:900 italic 56px "Inter"; text-shadow:0 3px 0 #000; }
#hook-x { position:absolute; left:735px; top:0; width:225px; height:300px; }
#hook-x .sk { position:absolute; inset:0; border:6px dashed #ffc83d; background:rgba(255,200,61,.12); transform:skewX(-8deg); }
#hook-x .c { position:absolute; left:0; right:0; top:60px; text-align:center; font:900 150px "Inter"; color:#ffc83d; line-height:1; }
#hook-k { position:absolute; left:0; right:0; top:1340px; text-align:center; font-size:80px; color:#fff; }
#hook-k b { color:#ffc83d; }
""", html=f"""
<div class="hud"><span class="l">PRU16 · MOD: FINAL BOSS</span><span class="r">3 BLOK · 1 KERUSI</span></div>
<div id="hook-pick">— PILIH CALON —</div>
<div class="k" id="hook-t">FINAL</div>
<div class="k" id="hook-t2">BOSS</div>
<div id="hook-bub"><span id="hook-b1">UMNO + PAS:</span><span id="hook-b2"> BUBAR PARLIMEN AWAL!</span></div>
<div id="hook-ro">{slots}<div id="hook-x" data-layout-allow-overlap><div class="sk"></div><div class="c">?</div></div></div>
<div class="k" id="hook-k">3 BLOK · <b>1 KERUSI PM</b></div>
""", js="")
hj = ['tl.fromTo("#hook-t",{opacity:0,scale:1.6},{opacity:1,scale:1,duration:.3,ease:"power4.out"},0.1);',
      'tl.fromTo("#hook-t2",{opacity:0,scale:1.6},{opacity:1,scale:1,duration:.3,ease:"power4.out"},0.4);',
      'tl.to("#hook-t2",{x:14,duration:.04,yoyo:true,repeat:5,ease:"none"},0.7);',
      'tl.fromTo("#hook-pick",{opacity:0,y:-20},{opacity:1,y:0,duration:.3},0.3);',
      'tl.fromTo("#hook-b1",{opacity:0},{opacity:1,duration:.15},1.85);',
      'tl.fromTo("#hook-b2",{opacity:0,x:40},{opacity:1,x:0,duration:.2},3.22);',
      'tl.fromTo("#hook-k",{opacity:0,scale:1.4},{opacity:1,scale:1,duration:.22,ease:"power4.out"},5.68);',
      'tl.fromTo("#hook-x",{opacity:0,scale:1.5},{opacity:1,scale:1,duration:.2,ease:"power4.out"},6.69);',
      'tl.to("#hook-x",{x:10,duration:.04,yoyo:true,repeat:5,ease:"none"},6.9);']
sfx("slam", 0.1); sfx("impact_s", 0.4); sfx("blip", 1.85); sfx("siren", 3.22); sfx("slam", 5.68); sfx("glitch", 6.69); sfx("impact", 6.69)
for i in range(3):
    t = 4.81 + i * 0.22
    hj.append(f'tl.fromTo("#hook-s{i}",{{opacity:0,y:60}},{{opacity:1,y:0,duration:.3,ease:"back.out(2)"}},{t:.2f});')
    sfx("blip", t)
S["hook"]["js"] = "\n".join(hj)

# ---------------------------------------------------------------- 2 BN · ZAHID
S["bn"] = fighter("bn", 1, "BN", "zahid", "ZAHID HAMIDI", "TIMBALAN PERDANA MENTERI · UMNO", 8.65, 10.0,
    [("✓ JOHOR · 48/56 KERUSI", GREEN, 11.45), ("✓ MELAKA · 24/28 (BN + PN)", GREEN, 12.17)],
    14.13, "KES AKALBUDI", "DILEPAS ≠ DIBEBASKAN (DNAA)", 15.54, 55,
    plate_col=BLUE, stamp=("BUKAN BEBAS", 16.33))

# ---------------------------------------------------------------- 3 PN · SAMSURI
S["pn"] = fighter("pn", 2, "PN", "samsuri", "SAMSURI", "PENGERUSI PN · PAS", 18.31, 19.59,
    [("★ PAS · 49 KERUSI · PARTI TERBESAR", GOLD, 20.49)],
    22.53, "PN DAH TAK ADA BERSATU", "", None, 60, plate_col=GREEN, left_in=True, name_size=100)

# ---------------------------------------------------------------- 4 PH · ANWAR
S["ph"] = fighter("ph", 3, "PH", "anwar", "ANWAR IBRAHIM", "PERDANA MENTERI · PKR", 24.66, 25.59,
    [("⚡ KUASA BUBAR PARLIMEN", GOLD, 27.41)],
    29.65, "MELAKA: PH CUMA 4/28", "PRN MELAKA · 14.11.2026", 30.81, 45, plate_col=RED, name_size=86)

# ---------------------------------------------------------------- 5 TWIST · SARAWAK / GPS
L = lambda t: local("twist", t)
dots = "".join(f'<i id="tw-d{k}" style="left:{(k % 14) * 64}px;top:{(k // 14) * 64}px"></i>' for k in range(82))
S["twist"] = dict(css=r"""
#tw-wait { position:absolute; left:0; right:0; top:620px; text-align:center; font-size:150px; color:#ff2d55; letter-spacing:-5px; }
#tw-a { position:absolute; left:0; right:0; top:420px; height:1150px; }
#tw-sw { position:absolute; left:0; right:0; top:20px; text-align:center; font-size:150px; letter-spacing:-6px; color:#ffc83d; }
#tw-sub { position:absolute; left:0; right:0; top:180px; text-align:center; font:700 32px "JetBrains Mono"; letter-spacing:4px; color:#9aa3c4; }
#tw-n { position:absolute; left:0; right:0; top:260px; text-align:center; line-height:.85; }
#tw-n .a { font:900 italic 300px "Inter"; color:#ffc83d; letter-spacing:-12px; text-shadow:0 10px 0 #000,0 0 60px rgba(255,200,61,.35); }
#tw-n .b { font:900 italic 140px "Inter"; color:#fff; letter-spacing:-6px; }
#tw-kl { position:absolute; left:0; right:0; top:600px; text-align:center; font:700 34px "JetBrains Mono"; letter-spacing:6px; color:#fff; }
#tw-g { position:absolute; left:92px; top:690px; width:896px; height:384px; }
#tw-g i { position:absolute; display:block; width:48px; height:48px; border-radius:50%; background:#1b2140; }
#tw-b { position:absolute; left:0; right:0; top:0; height:1920px; }
#tw-b .ph img { object-position:50% 100%; }
#tw-tie { position:absolute; left:60px; right:60px; top:1290px; }
#tw-tie .r { position:relative; height:44px; margin-top:12px; font:900 italic 36px "Inter"; }
#tw-tie .r span { position:absolute; left:0; top:0; width:90px; }
#tw-tie .r i { position:absolute; left:100px; top:10px; width:560px; height:26px; display:block; transform-origin:0 50%; background:#ff2d55; }
#tw-seri { position:absolute; right:60px; top:1300px; }
#tw-king { position:absolute; left:520px; top:860px; }
""", html=f"""
<div class="hud"><span class="l">⚠ PLOT TWIST · BLOK KE-4</span><span class="r">GPS</span></div>
<div class="k" id="tw-wait" data-layout-allow-overlap>TUNGGU DULU…</div>
<div id="tw-a" data-layout-allow-overlap>
 <div class="k" id="tw-sw">SARAWAK</div>
 <div id="tw-sub">PRN SARAWAK · 12.12.2026</div>
 <div id="tw-n"><span class="a" id="tw-nv">0</span><span class="b" id="tw-nb">/82</span></div>
 <div id="tw-kl">KERUSI DISAPU GPS</div>
 <div id="tw-g">{dots}</div>
</div>
<div id="tw-b" data-layout-allow-overlap>
 <div class="ph" id="tw-ph" data-layout-allow-overlap><img id="tw-sil" src="{PH}abangjo-sil.png" alt=""><img id="tw-img" src="{PH}abangjo-cut.png" alt=""></div>
 <div class="plate" id="tw-plate" data-layout-allow-overlap><div class="sk" style="border-color:#ffc83d"></div><div class="in">
  <div class="k nm" style="font-size:100px">ABANG JO</div><div class="role">PREMIER SARAWAK · PENGERUSI GPS</div>
  <div class="role" style="color:#fff;margin-top:14px">BLOK KE-4 · 77/82 KERUSI SARAWAK</div></div></div>
 <div id="tw-tie"><div class="r"><span style="color:#2f7bff">BN</span><i id="tw-t0"></i></div><div class="r"><span style="color:#2ecc71">PN</span><i id="tw-t1"></i></div><div class="r"><span style="color:#ff2d55">PH</span><i id="tw-t2"></i></div></div>
 <div class="stamp" id="tw-seri" style="color:#ffc83d;border-color:#ffc83d;font-size:60px">SERI</div>
 <div id="tw-king" data-layout-allow-overlap><div class="stamp" style="position:relative;font-size:56px;color:#ffc83d;border-color:#ffc83d">KINGMAKER?</div></div>
</div>
""", js="")
tw = ['tl.fromTo("#tw-wait",{opacity:0,scale:1.8},{opacity:1,scale:1,duration:.22,ease:"power4.out"},0.07);',
      'tl.to("#tw-wait",{x:16,duration:.04,yoyo:true,repeat:7,ease:"none"},0.3);',
      f'tl.to("#tw-wait",{{opacity:0,duration:.15}},{L(33.62)});',
      'tl.set("#tw-a",{opacity:0},0);',
      f'tl.to("#tw-a",{{opacity:1,duration:.1}},{L(33.72)});',
      f'tl.fromTo("#tw-sw",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L(33.77)});',
      f'tl.fromTo("#tw-sub",{{opacity:0}},{{opacity:1,duration:.2}},{L(34.2)});',
      f'tl.fromTo("#tw-n",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.2,ease:"back.out(2)"}},{L(35.21)});',
      f'const N={{v:0}};const ne=document.getElementById("tw-nv");tl.fromTo(N,{{v:0}},{{v:77,duration:.9,ease:"power2.out",onUpdate:()=>{{ne.textContent=Math.round(N.v);}}}},{L(35.21)});',
      f'tl.fromTo("#tw-nb",{{opacity:0,x:40}},{{opacity:1,x:0,duration:.2}},{L(37.38)});',
      f'tl.fromTo("#tw-kl",{{opacity:0}},{{opacity:1,duration:.2}},{L(37.5)});',
      f'tl.fromTo("#tw-g",{{opacity:0}},{{opacity:1,duration:.2}},{L(35.0)});',
      'tl.set("#tw-b",{opacity:0},0);',
      f'tl.to("#tw-a",{{opacity:0,y:-40,duration:.2}},{L(38.95)});',
      f'tl.to("#tw-b",{{opacity:1,duration:.1}},{L(39.0)});',
      f'tl.fromTo("#tw-ph",{{opacity:0,scale:.9}},{{opacity:1,scale:1,duration:.35,ease:"power3.out"}},{L(39.05)});',
      f'tl.fromTo("#tw-img",{{opacity:0}},{{opacity:1,duration:.3}},{L(40.08)});',
      f'tl.fromTo("#tw-sil",{{opacity:1}},{{opacity:0,duration:.3}},{L(40.08)});',
      f'tl.fromTo("#tw-plate",{{x:-1000}},{{x:0,duration:.4,ease:"power4.out"}},{L(40.03)});',
      f'tl.fromTo("#tw-seri",{{opacity:0,scale:1.8,rotation:-8}},{{opacity:1,scale:1,rotation:-8,duration:.2,ease:"power4.out"}},{L(39.66)});',
      f'tl.fromTo("#tw-king",{{opacity:0,scale:1.8,rotation:-8}},{{opacity:1,scale:1,rotation:-8,duration:.22,ease:"power4.out"}},{L(41.05)});',
      f'tl.to("#tw-king",{{x:12,duration:.04,yoyo:true,repeat:5,ease:"none"}},{L(41.3)});',
      f'tl.to("#tw-ph",{{scale:1.06,duration:2.5,ease:"none"}},{L(40.1)});']
for k in range(82):
    t = 35.21 + k * 0.011
    col = GOLD if k < 77 else "#3a4370"
    tw.append(f'tl.to("#tw-d{k}",{{backgroundColor:"{col}",duration:.08}},{L(t):.3f});')
for i in range(3):
    t = 39.1 + i * 0.12
    tw.append(f'tl.fromTo("#tw-t{i}",{{scaleX:0}},{{scaleX:.5,duration:.3,ease:"power2.out"}},{L(t):.3f});'); sfx("fill", t)
sfx("glitch", 32.57); sfx("siren", 32.57); sfx("impact", 32.62); sfx("slam", 33.77); sfx("blip", 34.2)
sfx("count", 35.21); sfx("fill", 35.3); sfx("slam", 37.38); sfx("stamp", 39.66); sfx("unlock", 40.08); sfx("slam", 40.03); sfx("stamp", 41.05); sfx("chime", 41.1)
S["twist"]["js"] = "\n".join(tw)

# ---------------------------------------------------------------- 6 CTA
CT = [("zahid", "BN", "ZAHID", "#2f7bff", 44.13), ("samsuri", "PN", "SAMSURI", "#2ecc71", 44.72),
      ("anwar", "PH", "ANWAR", "#ff2d55", 45.35), ("abangjo", "GPS", "ABANG JO", "#ffc83d", 46.07)]
pos = [(60, 690, 470, 340), (550, 690, 470, 340), (60, 1050, 470, 340), (550, 1050, 470, 340)]
cells = []
for i, ((k, tg, nm, c, _), (x, y, w, h)) in enumerate(zip(CT, pos)):
    cells.append(f'<div class="cs" id="cta-s{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><div class="sk" style="border-color:{c}"></div>'
                 f'<img src="{PH}{k}-cut.png" alt=""><span class="n"><b style="color:{c}">{tg}</b><br>{nm}</span></div>')
S["cta"] = dict(css=r"""
#cta-a { position:absolute; left:0; right:0; top:420px; text-align:center; font-size:80px; color:#4fd8ff; }
#cta-b { position:absolute; left:0; right:0; top:500px; text-align:center; font-size:150px; letter-spacing:-6px; color:#ff2d55; }
#root .cs { position:absolute; overflow:hidden; }
#root .cs .sk { position:absolute; inset:0; border:6px solid #2b3466; background:#11163a; transform:skewX(-6deg); }
#root .cs img { position:absolute; left:0; right:0; top:14px; width:100%; height:560px; object-fit:cover; object-position:50% 0; }
#root .cs .n { position:absolute; left:18px; bottom:10px; font:900 italic 36px "Inter"; line-height:1; text-shadow:0 0 12px #000,0 2px 0 #000; }
#root .cs .n b { font-size:60px; }
#cta-cur { position:absolute; border:10px solid #ffc83d; box-shadow:0 0 40px rgba(255,200,61,.8); }
#root .bub { position:absolute; background:#fff; color:#0a0d1f; font:900 46px "Inter"; padding:14px 30px; border-radius:40px; }
#cta-tm { position:absolute; right:64px; top:196px; font:700 28px "JetBrains Mono"; color:#ffc83d; letter-spacing:3px; }
#cta-k { position:absolute; left:0; right:0; top:1560px; text-align:center; font-size:84px; color:#ffc83d; }
""", html=f"""
<div class="hud"><span class="l">PRU16 · MOD: FINAL BOSS</span></div>
<div id="cta-tm">⏱ <span id="cta-tv">10</span></div>
<div class="k" id="cta-a">JADI SIAPA</div>
<div class="k" id="cta-b">FINAL BOSS?</div>
{''.join(cells)}
<div id="cta-cur" data-layout-allow-overlap style="left:60px;top:690px;width:470px;height:340px"></div>
<div class="bub" id="cta-u1" style="left:620px;top:1430px">GPS!!</div>
<div class="bub" id="cta-u2" style="left:90px;top:1430px">BN 🔥</div>
<div class="bub" id="cta-u3" style="left:390px;top:1430px">PH</div>
<div class="k" id="cta-k">KOMEN SEKARANG ↓</div>
""", js="")
L = lambda t: local("cta", t)
cj = [f'tl.fromTo("#cta-a",{{opacity:0,y:-30}},{{opacity:1,y:0,duration:.25}},{L(42.65)});',
      f'tl.fromTo("#cta-b",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.25,ease:"power4.out"}},{L(43.2)});',
      f'tl.fromTo("#cta-cur",{{opacity:0}},{{opacity:1,duration:.1}},{L(44.08)});',
      f'const C={{v:10}};const ce=document.getElementById("cta-tv");tl.fromTo(C,{{v:10}},{{v:3,duration:7.5,ease:"none",onUpdate:()=>{{ce.textContent=Math.ceil(C.v);}}}},0.2);',
      f'tl.fromTo("#cta-k",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:.22,ease:"power4.out"}},{L(47.37)});']
sfx("slam", 43.2); sfx("slam", 47.37)
for i in range(4):
    t = 42.7 + i * 0.12
    cj.append(f'tl.fromTo("#cta-s{i}",{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.25,ease:"back.out(2)"}},{L(t):.3f});'); sfx("blip", t)
moves = [(i, CT[i][4]) for i in range(4)] + [(j % 4, 46.6 + j * 0.3) for j in range(4)] + [(3, 47.9)]
for i, t in moves:
    x, y, w, h = pos[i]
    cj.append(f'tl.to("#cta-cur",{{x:{x-60},y:{y-690},duration:.12,ease:"power2.out"}},{L(t):.3f});'); sfx("tick", t)
for k, t in (("u1", 47.9), ("u2", 48.15), ("u3", 48.4)):
    cj.append(f'tl.fromTo("#cta-{k}",{{opacity:0,scale:.4,y:40}},{{opacity:1,scale:1,y:0,duration:.25,ease:"back.out(2.5)"}},{L(t)});'); sfx("pop", t)
S["cta"]["js"] = "\n".join(cj)


def scene_file(sid, dur, d):
    return f"""<template>
<style>{BASE_CSS}{d['css']}</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-start="0" data-duration="{dur:.3f}">
{d['html']}
</div>
<script>
(function(){{
const tl = gsap.timeline({{ paused: true }});
{d['js']}
window.__timelines["{sid}"] = tl;
}})();
</script>
</template>
"""

# ---------------------------------------------------------------- CAPTIONS (top band, punchy word-by-word)
# Text comes from the user's script; times from the transcript, matched word by word.
raw = json.load(open(os.path.join(ROOT, "assets", "transcript.json")))
script = open(os.path.join(ROOT, "assets", "script.txt")).read().split()
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
sm = difflib.SequenceMatcher(None, [norm(w) for w in script], [norm(w["text"]) for w in raw], autojunk=False)
tm = {}
for tag, a0, a1, b0, b1 in sm.get_opcodes():
    if tag == "equal" or (tag == "replace" and a1 - a0 == b1 - b0):
        for k in range(a1 - a0): tm[a0 + k] = (raw[b0 + k]["start"], raw[b0 + k]["end"])
    elif tag == "replace":   # spread the script words over the matched transcript span
        s0, s1 = raw[b0]["start"], raw[b1 - 1]["end"]; n = a1 - a0
        for k in range(n): tm[a0 + k] = (s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n)
missing = [i for i in range(len(script)) if i not in tm]
for i in missing:   # interpolate between neighbours
    p = max([j for j in tm if j < i], default=None); q = min([j for j in tm if j > i], default=None)
    a = tm[p][1] if p is not None else 0.05; b = tm[q][0] if q is not None else a + 0.3
    tm[i] = (a, max(a + 0.1, b))
W_ = [dict(text=w, start=tm[i][0], end=tm[i][1]) for i, w in enumerate(script)]
if missing: print("interpolated:", [script[i] for i in missing])
HOT = {"tapi", "bukan", "dilepas,", "seri,", "bersatu."}
MAXC = 19
def Lw(ws): return len(" ".join(x["text"] for x in ws))
def split_bal(ws):
    if Lw(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(Lw(ws[:k]), Lw(ws[k:])) + (8 if ws[k-1]["text"].lower() in ("di", "ke", "dan", "yang", "untuk", "dalam") else 0))
    return split_bal(ws[:best]) + split_bal(ws[best:])
sents, cur = [], []
for i, w in enumerate(W_):
    cur.append(w); nxt = W_[i+1] if i + 1 < len(W_) else None
    if nxt is None or re.search(r"[.?:!…]$", w["text"]) or nxt["start"] - w["end"] > 0.35:
        sents.append(cur); cur = []
groups = []
for snt in sents:
    clauses, c = [], []
    for w in snt:
        c.append(w)
        if w["text"].endswith(","): clauses.append(c); c = []
    if c: clauses.append(c)
    pack = []
    for cl in clauses:
        if pack and Lw(pack + cl) <= MAXC: pack = pack + cl
        else:
            if pack: groups.extend(split_bal(pack))
            pack = cl
    if pack: groups.extend(split_bal(pack))
cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    g0 = max(0.05, g[0]["start"] - 0.06)
    nxt0 = groups[gi+1][0]["start"] - 0.06 if gi + 1 < len(groups) else VO_DUR + 0.3
    g1 = min(g[-1]["end"] + 0.5, nxt0)
    spans = "".join(f'<span class="w" id="cap-{gi}-{wi}">{w["text"]}{" " if wi + 1 < len(g) else ""}</span>' for wi, w in enumerate(g))
    cap_html.append(f'<div class="grp" id="cap-{gi}">{spans}</div>')
    js = [f'tl.set("#cap-{gi}",{{opacity:1,visibility:"visible"}},{g0:.3f});']
    for wi, w in enumerate(g):
        hot = w["text"].lower() in HOT
        ts = max(g0, w["start"] - 0.03)
        js.append(f'tl.fromTo("#cap-{gi}-{wi}",{{opacity:0,scale:1.35,color:"{GOLD}"}},{{opacity:1,scale:1,duration:.12,ease:"power3.out"}},{ts:.3f});')
        nt = g[wi+1]["start"] - 0.03 if wi + 1 < len(g) else g1 - 0.12
        js.append(f'tl.set("#cap-{gi}-{wi}",{{color:"{RED if hot else "#ffffff"}"}},{max(ts + 0.12, nt):.3f});')
    js.append(f'tl.to("#cap-{gi}",{{opacity:0,duration:.08}},{g1-0.08:.3f});tl.set("#cap-{gi}",{{visibility:"hidden"}},{g1:.3f});')
    cap_js.append("".join(js))
CAP = f"""<template>
<style>
#root {{ position:absolute; inset:0; }}
#root .grp {{ position:absolute; left:60px; right:60px; top:262px; text-align:center; opacity:0; visibility:hidden; }}
#root .w {{ display:inline-block; white-space:pre; font:900 italic 74px "Inter",sans-serif; text-transform:uppercase; letter-spacing:-2px; color:#fff;
  text-shadow:0 5px 0 #000,0 0 22px rgba(0,0,0,.9); -webkit-text-stroke:2px #000; paint-order:stroke fill; }}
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

# ---------------------------------------------------------------- INDEX
hosts = "\n".join(
    f'  <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{en-st:.3f}" '
    f'data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920"></div>' for sid, st, en in SCENES)
CUTS = [s for _, s, _ in SCENES[1:]]
for t in CUTS: sfx("glitch", t - 0.04)
HOTS = [(6.69, 7.9), (14.13, 17.6), (22.53, 24.2), (29.65, 32.5), (32.57, 33.7)]   # red mood
GOLDS = [(35.21, 42.6)]
INDEX = f"""<!doctype html>
<html lang="ms">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/lib/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#0a0d1f; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; }}
#bg {{ position:absolute; inset:0; background:#0a0d1f; }}
.glow {{ position:absolute; inset:0; }}
#g-blue {{ background:radial-gradient(ellipse 85% 48% at 50% 40%,#22348a 0,rgba(10,13,31,0) 75%); }}
#g-red {{ background:radial-gradient(ellipse 85% 48% at 50% 40%,#6a0b24 0,rgba(10,13,31,0) 75%); opacity:0; }}
#g-gold {{ background:radial-gradient(ellipse 85% 48% at 50% 40%,#6a4a08 0,rgba(10,13,31,0) 75%); opacity:0; }}
#stripes {{ position:absolute; left:-600px; top:-600px; width:2400px; height:3200px; }}
#stripes i {{ position:absolute; inset:0; display:block; background:repeating-linear-gradient(115deg,rgba(255,255,255,.04) 0 36px,transparent 36px 120px); }}
#vig {{ position:absolute; inset:0; background:radial-gradient(ellipse 80% 62% at 50% 45%,transparent 55%,rgba(0,0,0,.7)); z-index:21; }}
#flash {{ position:absolute; inset:0; z-index:22; background:#ff2d55; opacity:0; }}
#glitch {{ position:absolute; inset:0; z-index:23; opacity:0; }}
#glitch i {{ position:absolute; left:0; right:0; display:block; }}
#captions {{ z-index:30; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bg" data-layout-ignore></div>
  <div class="glow" id="g-blue" data-layout-ignore></div>
  <div class="glow" id="g-red" data-layout-ignore></div>
  <div class="glow" id="g-gold" data-layout-ignore></div>
  <div id="stripes" data-layout-ignore><i></i></div>
{hosts}
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <div id="vig" data-layout-ignore></div>
  <div id="flash" data-layout-ignore></div>
  <div id="glitch" data-layout-ignore><i style="top:420px;height:26px;background:rgba(255,45,85,.55)"></i><i style="top:760px;height:12px;background:rgba(79,216,255,.5)"></i><i style="top:1010px;height:40px;background:rgba(255,255,255,.16)"></i><i style="top:1240px;height:8px;background:rgba(255,200,61,.6)"></i></div>
  <audio id="vo" class="clip" src="assets/voiceover.mp3" data-start="0" data-duration="{VO_DUR}" data-track-index="4" data-volume="1"></audio>
  <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.5"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#stripes",{{x:0}},{{x:-480,duration:{TOTAL},ease:"none"}},0);
tl.set("#glitch",{{opacity:0,x:0}},0);
tl.set("#flash",{{opacity:0}},0);
{json.dumps(HOTS)}.forEach(([a,b]) => {{
  tl.to("#g-red",{{opacity:1,duration:.3}},a); tl.to("#g-blue",{{opacity:0,duration:.3}},a);
  tl.to("#flash",{{opacity:.45,duration:.04}},a); tl.to("#flash",{{opacity:0,duration:.35}},a+.05);
  tl.to("#g-red",{{opacity:0,duration:.3}},b); tl.to("#g-blue",{{opacity:1,duration:.3}},b);
}});
{json.dumps(GOLDS)}.forEach(([a,b]) => {{
  tl.to("#g-gold",{{opacity:1,duration:.3}},a); tl.to("#g-blue",{{opacity:0,duration:.3}},a);
  tl.to("#g-gold",{{opacity:0,duration:.4}},b); tl.to("#g-blue",{{opacity:1,duration:.4}},b);
}});
{json.dumps(CUTS + [40.08])}.forEach(t => {{
  tl.to("#glitch",{{opacity:1,duration:.03}},t-0.05);
  tl.to("#glitch",{{x:18,duration:.03}},t-0.02);
  tl.set("#glitch",{{x:0}},t+0.12);
  tl.to("#glitch",{{opacity:0,duration:.05}},t+0.07);
}});
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""

os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
for sid, st, en in SCENES:
    open(os.path.join(ROOT, "compositions", f"{sid}.html"), "w").write(scene_file(sid, en - st, S[sid]))
open(os.path.join(ROOT, "compositions", "captions.html"), "w").write(CAP)
open(os.path.join(ROOT, "index.html"), "w").write(INDEX)
json.dump({"dur": TOTAL, "events": sorted(SFX, key=lambda e: e[1])}, open(os.path.join(ROOT, "assets", "sfx_events.json"), "w"))
print("groups:", len(groups)); print(" | ".join(" ".join(w["text"] for w in g) for g in groups))
