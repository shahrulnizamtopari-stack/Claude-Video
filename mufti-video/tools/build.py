#!/usr/bin/env python3
"""Build index.html + compositions/*.html for mufti-video ("12 Lawan 1"): MERAH BIRU cards over a 3D map animation.
Helpers from bersatu-video/tools/build.py. The globe, camera and pins live in assets/world.js (absolute VO seconds)."""
import json, os, random, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_LEN, TOTAL = 49.44, 51.6
CUT = [("hook", 0), ("peta", 4.72), ("takrif", 9.23), ("aliran", 13.31), ("sokong", 18.11), ("maza", 23.75), ("luar", 26.83),
       ("titah", 31.67), ("ramai", 39.27), ("seorang", 43.03), ("pilih", 46.80)]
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
def man(mid, x, y, w, col):
    """Generic mufti icon (nobody in particular)."""
    return (f'<svg id="{mid}" style="position:absolute;left:{x}px;top:{y}px" width="{w}" height="{w*1.1:.0f}" viewBox="0 0 100 110"><path d="M8 110c0-28 17-42 42-42s42 14 42 42z" fill="{col}"/><circle cx="50" cy="42" r="21" fill="{col}"/>'
            f'<path d="M24 34c0-18 11-28 26-28s26 10 26 28c-8 5-17 7-26 7s-18-2-26-7z" fill="#fff"/><path d="M27 32c14-2 30-9 38-20M36 38c14-1 28-7 38-16" stroke="#b9c4e4" stroke-width="2.5" fill="none"/></svg>')
S = {}

# 01 HOOK: frame 0 is complete, so it works as the thumbnail
S["hook"] = dict(css="", html=f'<div class="kick">RUU MUFTI WILAYAH PERSEKUTUAN</div>'
    '<div class="big" id="hook-12" style="left:40px;width:530px;top:380px">12</div>'
    f'<div class="big" id="hook-1" style="left:590px;width:450px;top:380px;color:{RED}">1</div>'
    + "".join(man(f"hook-m{i}", 62 + (i % 4) * 124, 700 + (i // 4) * 146, 112, BLUE) for i in range(12))
    + f'<div id="hook-div" style="position:absolute;left:566px;top:400px;width:4px;height:760px;background:linear-gradient(transparent,rgba(255,255,255,.6),transparent)"></div>'
    + portrait("hook-por", "maza-sq", 632, 712, 372, ring=RED)
    + '<div class="c" id="hook-s" style="left:40px;right:auto;width:530px;top:1170px"><span class="pill pb">SOKONG</span></div>'
    '<div class="c" id="hook-b" style="left:590px;right:auto;width:450px;top:1170px"><span class="pill pr">BANTAH</span></div>',
js=bump("#hook-12", .1, 1.14) + "".join(f'tl.fromTo("#hook-m{i}",{{y:0}},{{y:-22,duration:.12,yoyo:true,repeat:1,ease:"sine.out",immediateRender:false}},{.3 + i*.045:.3f});\n' for i in range(12))
   + bump("#hook-s", .98, 1.18) + bump("#hook-1", 1.66, 1.3, .13) + bump("#hook-por", 1.9, 1.1, .16) + bump("#hook-b", 2.42, 1.22) + shake("#hook-cam", 2.46, 14)
   + bump("#hook-12", 3.75, 1.12, .2) + bump("#hook-1", 4.2, 1.18, .2))

# 02 PETA: globe flies in; 2024, Parliament, then Kuala Lumpur
S["peta"] = dict(css="", html='<div class="kick">DEWAN RAKYAT · JULAI 2024</div><div class="big" id="peta-y" style="left:0;right:0;top:390px;letter-spacing:-10px">2024</div>'
    '<div id="peta-w" class="glass" style="left:90px;top:1010px;width:900px;height:390px;overflow:hidden;border:4px solid #fff;clip-path:inset(0 round 32px)"><img id="peta-img" src="../assets/photos/parlimen.jpg" style="width:100%;height:100%;object-fit:cover;filter:grayscale(1) contrast(1.1) brightness(.82)">'
    '<div style="position:absolute;left:0;right:0;bottom:0;height:150px;background:linear-gradient(transparent,rgba(4,8,22,.95))"></div><div style="position:absolute;left:32px;bottom:26px;font:900 38px Inter;line-height:1">Kerajaan bentang RUU</div></div>'
    '<div class="c" id="peta-r" style="top:400px"><span class="pill pw" style="font-size:54px;letter-spacing:0;padding:26px 48px">RUU MUFTI</span></div>'
    '<div class="h" id="peta-p" style="top:1190px;font-size:84px">Wilayah<br>Persekutuan</div>',
js=hide("#peta-y") + f'tl.fromTo("#peta-y",{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:.24,ease:"power4.in",immediateRender:false}},{L("peta",5.1)});\n' + shake("#peta-cam", L("peta", 5.34), 10, 5)
   + out("#peta-y", L("peta", 7.1)) + rise("#peta-w", L("peta", 6.3), 120) + 'tl.fromTo("#peta-img",{scale:1},{scale:1.12,duration:2,ease:"none"},1.5);\n' + out("#peta-w", L("peta", 7.72))
   + pop("#peta-r", L("peta", 7.26), 1.7) + rise("#peta-p", L("peta", 7.85), 60, .35))

# 03 TAKRIF: the bill, one line catches fire
S["takrif"] = dict(css="", html='<div class="kick">ISI RUU YANG JADI PANAS</div>'
    '<div class="glass" id="tk-doc" style="left:140px;top:420px;width:800px;height:830px;padding:56px;background:#eef0ff;border:0"><div style="font:900 28px Inter;line-height:1;letter-spacing:5px;color:#5b6582">RANG UNDANG-UNDANG</div>'
    '<div style="font:900 58px Inter;line-height:1.1;letter-spacing:-2px;color:#0a0f1f;margin-top:24px">Mufti (Wilayah-Wilayah Persekutuan) 2024</div>'
    + "".join(f'<div class="tkl" style="position:absolute;left:56px;top:{y}px;height:16px;border-radius:8px;background:#c3cae0;width:{w}px"></div>' for y, w in [(296,680),(332,640),(368,690),(690,680),(726,600)]) + '</div>'
    f'<div id="tk-hot" style="position:absolute;left:70px;top:830px;width:940px;height:250px;border-radius:34px;background:{BLUE};box-shadow:0 0 90px rgba(47,107,255,.85);text-align:center"><div id="tk-q" style="font:900 34px Inter;line-height:1;letter-spacing:9px;margin-top:38px">SIAPA</div><div id="tk-a" style="font:900 74px Inter;line-height:1.05;letter-spacing:-2.5px;margin-top:14px">Ahli Sunnah<br>Wal Jamaah?</div></div>',
js='tl.fromTo("#tk-doc",{y:160,rotation:-5},{y:0,rotation:-2,duration:.5,ease:"power3.out"},0);\n'
   + bump("#tk-doc", L("takrif", 9.8), 1.04) + shake("#takrif-cam", L("takrif", 9.8), 10, 7)
   + hide("#tk-hot") + f'tl.fromTo("#tk-hot",{{opacity:0,scaleX:.3,scaleY:.12}},{{opacity:1,scaleX:1,scaleY:1,duration:.4,ease:"back.out(1.5)",immediateRender:false}},{L("takrif",10.72)});\n'
   + f'tl.to(".tkl",{{opacity:.35,duration:.3}},{L("takrif",10.72)});\n' + pop("#tk-q", L("takrif", 11.45), 1.6) + pop("#tk-a", L("takrif", 11.72), 1.25))

# 04 ALIRAN
def tile(i, x, n, t): return (f'<div class="glass" id="al-t{i}" style="left:{x}px;top:690px;width:460px;height:360px;border:3px solid {BLUE};box-shadow:0 0 80px rgba(47,107,255,.4);text-align:center">'
    f'<div style="margin:52px auto 0;width:104px;height:104px;border-radius:50%;background:{BLUE};font:900 52px Inter;line-height:104px">{n}</div><div style="font:900 68px Inter;line-height:1;letter-spacing:-2.5px;margin-top:48px">{t}</div></div>')
S["aliran"] = dict(css="", html='<div class="kick">TAKRIF DALAM RUU</div><div class="h" id="al-h" style="top:420px;font-size:140px">AKIDAH</div>'
    f'<svg style="position:absolute;left:0;top:576px;overflow:visible" width="1080" height="114"><path id="al-l" d="M540 0V52M540 52H290V114M540 52H790V114" stroke="{BLUE2}" stroke-width="7" fill="none" pathLength="1" stroke-dasharray="1 1"/></svg>'
    + tile(1, 60, 1, "Asyairah") + tile(2, 560, 2, "Maturidiah") + '<div class="note" id="al-n" style="top:1110px;font-size:32px">Fiqah: mazhab Syafie, dengan menghormati<br>tiga mazhab lain</div>',
js=pop("#al-h", L("aliran", 13.74), 1.6) + f'tl.fromTo("#al-l",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:.55,ease:"power2.inOut"}},{L("aliran",15.35)});\n'
   + pop("#al-t1", L("aliran", 16.22), 1.3) + pop("#al-t2", L("aliran", 17.12), 1.3) + rise("#al-n", L("aliran", 14.35), 30))

# 05 SOKONG: states light up on the globe (assets/world.js), counter in step
F0, FS = 18.95, .2
row = lambda i, y, t: (f'<div class="glass" id="sk-r{i}" style="left:90px;top:{y}px;width:900px;height:130px"><div style="position:absolute;left:34px;top:33px;width:64px;height:64px;border-radius:50%;background:{BLUE};box-shadow:0 0 0 4px #fff">'
    f'<svg width="64" height="64" viewBox="0 0 64 64"><path d="M18 33l10 10 19-21" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div><div style="position:absolute;left:130px;top:42px;font:900 44px Inter;line-height:46px;letter-spacing:-1px">{t}</div></div>')
S["sokong"] = dict(css="", html='<div class="kick">HUJAH PENYOKONG</div><div class="c" id="sk-n" style="top:380px;font:900 150px Inter;line-height:1;letter-spacing:-6px;text-shadow:0 0 50px #000"><span id="sk-c">0</span> <span style="font-size:76px;letter-spacing:-2px">mufti sokong</span></div>'
    + row(1, 1000, "Perkukuh institusi agama") + row(2, 1156, "Bendung ajaran menyeleweng") + '<div class="note" id="sk-s" style="top:1318px">Sokongan dilaporkan setakat 12 Julai 2024</div>',
js=count_js("#sk-c", 0, 12, L("sokong", F0), 12 * FS, "Math.floor(v+1e-6)", "none") + bump("#sk-n", L("sokong", F0 + 12 * FS), 1.1)
   + rise("#sk-r1", L("sokong", 19.8), 70) + rise("#sk-r2", L("sokong", 21.86), 70) + rise("#sk-s", .3, 20))

# 06 MAZA: camera dives to Perlis (right), portrait on the left
S["maza"] = dict(css="", html='<div class="kick">SUARA YANG MEMBANTAH</div>'
    f'<div id="mz-p" style="position:absolute;left:60px;top:420px;width:500px;height:590px;border-radius:36px;overflow:hidden;border:7px solid {RED};box-shadow:0 0 90px rgba(229,72,77,.6);clip-path:inset(0 round 36px)"><img id="mz-i" src="../assets/photos/maza-tall.jpg" style="display:block;width:100%;height:100%;object-fit:cover"></div>'
    '<div id="mz-n" style="position:absolute;left:60px;top:1060px;font:900 132px Inter;line-height:1;letter-spacing:-5px;text-shadow:0 6px 40px #000">Dr MAZA</div>'
    '<div id="mz-t" style="position:absolute;left:60px;top:1226px"><span class="pill pr" style="font-size:40px">MUFTI PERLIS</span></div>'
    '<div style="position:absolute;left:64px;top:1330px;font:700 28px Inter;line-height:1;color:#a3abc4;text-shadow:0 2px 10px #000">Foto: Mohd Hafizuddin Husin / Flickr</div>',
js=hide("#mz-p") + f'tl.fromTo("#mz-p",{{opacity:0,x:-260,rotation:-7}},{{opacity:1,x:0,rotation:-2,duration:.42,ease:"back.out(1.5)",immediateRender:false}},{L("maza",24.35)});\n'
   + 'tl.fromTo("#mz-i",{scale:1.02},{scale:1.13,duration:3,ease:"none"},0);\n' + rise("#mz-t", L("maza", 24.05), 40, .3) + pop("#mz-n", L("maza", 25.25), 1.35) + shake("#maza-cam", L("maza", 26.26), 13, 9))

# 07 LUAR: people inside two circles, some left outside
random.seed(4)
IN = [(270,640),(330,790),(215,745),(400,600),(430,820),(505,700),(560,770),(590,610),(690,800),(760,620),(700,690),(850,710),(810,820),(300,880),(780,890)]
OUT = [(100,1010),(238,1066),(384,1024),(690,1024),(842,1066),(984,1010)]
S["luar"] = dict(css="#luar-svg{position:absolute;left:0;top:0}", html='<div class="kick">KEBIMBANGAN DR MAZA</div><svg id="luar-svg" width="1080" height="1920">'
    + "".join(f'<circle class="lc" cx="{x}" cy="735" r="238" fill="rgba(47,107,255,.3)" stroke="{BLUE2}" stroke-width="7"/>' for x in (365, 715))
    + "".join(f'<circle id="li{i}" cx="{x}" cy="{y}" r="17" fill="#fff"/>' for i, (x, y) in enumerate(IN))
    + "".join(f'<g id="lo{i}"><circle cx="{x}" cy="{y}" r="19" fill="#070a14" stroke="#fff" stroke-width="7"/></g>' for i, (x, y) in enumerate(OUT))
    + '</svg><div class="c" style="left:180px;right:auto;width:370px;top:430px;font:900 34px Inter;letter-spacing:2px">ASYAIRAH</div><div class="c" style="left:530px;right:auto;width:370px;top:430px;font:900 34px Inter;letter-spacing:2px">MATURIDIAH</div>'
    '<div class="h" id="lu-h" style="top:1130px;font-size:112px">Yang di luar?</div><div class="c" id="lu-p" style="top:1286px"><span class="pill pw" style="font-size:44px">DIANGGAP SESAT?</span></div>',
js='tl.fromTo(".lc",{scale:.2,opacity:0,transformOrigin:"50% 50%"},{scale:1,opacity:1,duration:.45,ease:"back.out(1.4)",stagger:.08},0);\n'
   + "".join(f'tl.fromTo("#li{i}",{{x:{random.randint(-240,240)},y:{random.randint(260,460)},opacity:0}},{{x:0,y:0,opacity:1,duration:.7,ease:"power3.out"}},{.25+i*.05:.2f});\n' for i in range(len(IN)))
   + "".join(hide(f"#lo{i}") + f'tl.fromTo("#lo{i}",{{opacity:0,y:120}},{{opacity:1,y:0,duration:.4,ease:"power2.out",immediateRender:false}},{L("luar",28.3)+i*.06:.2f});\n'
             f'tl.to("#lo{i}",{{y:-46,duration:.22,yoyo:true,repeat:1,ease:"sine.out"}},{L("luar",29.05)+i*.05:.2f});\n'
             f'tl.to("#lo{i} circle",{{stroke:"{RED}",duration:.12}},{L("luar",31.1)});\n' for i in range(6))
   + pop("#lu-h", L("luar", 28.4), 1.35) + pop("#lu-p", L("luar", 30.7), 1.6) + bump("#lu-p", L("luar", 31.13), 1.12))

# 08 TITAH: calm. Portrait beside Perlis, then the nine royal states and the decree
S["titah"] = dict(css="", html='<div class="kick">TITAH · JULAI 2024</div><div id="ti-a" style="position:absolute;inset:0">'
    + portrait("ti-por", "raja-sq", 74, 440, 480, ring="#eef0ff") +
    '<div style="position:absolute;left:70px;top:1010px;font:900 112px Inter;line-height:1;letter-spacing:-4px;text-shadow:0 6px 40px #000">Raja Perlis</div><div style="position:absolute;left:74px;top:1144px;font:700 38px Inter;line-height:1.35;color:#d5daee;text-shadow:0 2px 16px #000">Tuanku Syed Sirajuddin<br>Jamalullail</div>'
    '<div style="position:absolute;left:76px;top:1290px;font:700 28px Inter;line-height:1;color:#a3abc4;text-shadow:0 2px 10px #000">Foto: Kedutaan AS Kuala Lumpur, 2018</div></div>'
    '<div id="ti-b" class="c" style="top:384px"><span class="pill pw" style="font-size:42px">MAJLIS RAJA-RAJA</span></div>'
    '<div class="glass" id="ti-c" style="left:70px;top:1010px;width:940px;height:390px;border-color:rgba(255,255,255,.4)">' + portrait("ti-s", "raja-sq", 40, 44, 150, ring="#eef0ff", glow=False)
    + '<div style="position:absolute;left:226px;top:46px;right:34px;font:900 47px Inter;line-height:1.3;letter-spacing:-1px">Baginda <span id="ti-k" style="background:linear-gradient(#fff,#fff) no-repeat 0 0/0% 100%;padding:0 12px;border-radius:8px">tidak berkenan</span> nama Majlis Raja-Raja digunakan untuk menyokong RUU ini</div>'
    '<div style="position:absolute;left:226px;bottom:36px;font:700 28px Inter;line-height:1;color:#a3abc4">Ringkasan titah · Sinar Harian, 10 Julai 2024</div></div>',
js=hide("#ti-a") + f'tl.fromTo("#ti-a",{{opacity:0,y:50}},{{opacity:1,y:0,duration:.6,ease:"power2.out",immediateRender:false}},{L("titah",32.1)});\n' + out("#ti-a", L("titah", 33.95), .3)
   + rise("#ti-c", L("titah", 33.98), 90, .55) + f'tl.fromTo("#ti-k",{{backgroundSize:"0% 100%",color:"#eef0ff"}},{{backgroundSize:"100% 100%",color:"#0a0f1f",duration:.55,ease:"power1.inOut"}},{L("titah",34.35)});\n'
   + rise("#ti-b", L("titah", 35.45), 30, .5))

# 09/10 balance scale: same rig, tips one way then the other
def rig(p, h):
    return (f'<div class="h" id="{p}-h" style="top:400px;font-size:104px">{h}</div><svg style="position:absolute;left:0;top:560px;overflow:visible" width="1080" height="800" viewBox="0 0 1080 800">'
    f'<path d="M540 130L450 760H630z" fill="#16224a" stroke="rgba(255,255,255,.3)" stroke-width="3"/><path d="M400 760H680" stroke="#eef0ff" stroke-width="14" stroke-linecap="round"/>'
    f'<g id="{p}-beam"><rect x="180" y="118" width="720" height="24" rx="12" fill="#eef0ff"/><circle cx="540" cy="130" r="30" fill="#fff"/>'
    + "".join(f'<g id="{p}-{k}"><path d="M{x} 130L{x-130} 390M{x} 130L{x+130} 390" stroke="#8a93ad" stroke-width="5"/>{top}<path d="M{x-155} 390h310c-6 100-70 150-155 150s-149-50-155-150z" fill="{col}"/><text x="{x}" y="502" text-anchor="middle" font-family="Inter" font-weight="900" font-size="112" letter-spacing="-5" fill="#fff">{n}</text></g>'
              for k, x, n, col, top in [("l", 210, "12", BLUE, "".join(f'<g transform="translate({cx} {cy}) scale(.62)"><path d="M8 110c0-28 17-42 42-42s42 14 42 42z" fill="{BLUE}"/><circle cx="50" cy="42" r="21" fill="{BLUE}"/><path d="M24 34c0-18 11-28 26-28s26 10 26 28c-8 5-17 7-26 7s-18-2-26-7z" fill="#fff"/></g>' for cx, cy in [(179,255),(110,322),(156,322),(202,322),(248,322)])),
                                        ("r", 870, "1", RED, f'<clipPath id="{p}-cl"><circle cx="870" cy="318" r="78"/></clipPath><circle cx="870" cy="318" r="86" fill="{RED}"/><image href="../assets/photos/maza-sq.jpg" x="792" y="240" width="156" height="156" clip-path="url(#{p}-cl)"/>')])
    + '</g></svg>')
def tilt(p, a, b, t, d=.55): return (f'tl.fromTo("#{p}-beam",{{rotation:{a},svgOrigin:"540 130"}},{{rotation:{b},duration:{d},ease:"back.out(1.7)"}},{t});\n'
    + "".join(f'tl.fromTo("#{p}-{k}",{{rotation:{-a},svgOrigin:"{x} 130"}},{{rotation:{-b},duration:{d},ease:"back.out(1.7)"}},{t});\n' for k, x in (("l", 210), ("r", 870))))
S["ramai"] = dict(css="", html='<div class="kick">FIKIR SEKEJAP</div>' + rig("rm", f'Ramai = <span style="color:{BLUE2}">betul?</span>'),
js=tilt("rm", 0, -11, L("ramai", 39.66)) + pop("#rm-h", L("ramai", 39.66), 1.4) + bump("#rm-h", L("ramai", 40.8), 1.08)
   + f'tl.to("#rm-r",{{rotation:17,duration:.09,yoyo:true,repeat:7,ease:"sine.inOut"}},{L("ramai",42.3)});\n')
S["seorang"] = dict(css="", html='<div class="kick">FIKIR SEKALI LAGI</div>' + rig("so", f'Seorang = <span style="color:{RED}">betul?</span>'),
js=tilt("so", -11, 11, L("seorang", 43.32), .6) + pop("#so-h", L("seorang", 43.32), 1.4) + bump("#so-h", L("seorang", 44.3), 1.08)
   + f'tl.to("#so-l",{{rotation:-17,duration:.09,yoyo:true,repeat:7,ease:"sine.inOut"}},{L("seorang",45.2)});\n')

# 11 PILIH
S["pilih"] = dict(css="#pl-a,#pl-b{position:absolute;top:560px;width:460px;height:620px;border-radius:44px;text-align:center}", html='<div class="kick">GILIRAN ANDA</div><div class="h" style="top:400px;font-size:100px">Anda dengan siapa?</div>'
    f'<div id="pl-a" style="left:60px;background:{BLUE};box-shadow:0 0 110px rgba(47,107,255,.6)">' + "".join(man(f"pl-m{i}", 32 + (i % 6) * 67, 60 + (i // 6) * 96, 62, "#bcd0ff") for i in range(12))
    + '<div style="position:absolute;left:0;right:0;top:266px;font:900 250px Inter;line-height:1;letter-spacing:-11px">12</div><div style="position:absolute;left:0;right:0;top:534px;font:900 38px Inter;line-height:1;letter-spacing:3px">SOKONG</div></div>'
    f'<div id="pl-b" style="left:560px;background:{RED};box-shadow:0 0 110px rgba(229,72,77,.6)">' + portrait("pl-por", "maza-sq", 122, 44, 216, ring="#fff", glow=False)
    + '<div style="position:absolute;left:0;right:0;top:266px;font:900 250px Inter;line-height:1">1</div><div style="position:absolute;left:0;right:0;top:534px;font:900 38px Inter;line-height:1;letter-spacing:3px">BANTAH</div></div>'
    '<div class="c" id="pl-k" style="top:1250px"><span class="pill pw" style="font-size:52px;letter-spacing:0;padding:28px 54px">12 ATAU 1? KOMEN ↓</span></div>',
js=rise("#pl-a", .02, 120) + rise("#pl-b", .12, 120)
   + f'tl.to("#pl-a",{{scale:1.09,duration:.2,yoyo:true,repeat:1}},{L("pilih",47.68)});\ntl.to("#pl-b",{{opacity:.45,duration:.16}},{L("pilih",47.62)});\ntl.to("#pl-b",{{opacity:1,duration:.12}},{L("pilih",48.45)});\n'
   + f'tl.to("#pl-a",{{opacity:.45,duration:.16}},{L("pilih",48.45)});\ntl.to("#pl-b",{{scale:1.09,duration:.2,yoyo:true,repeat:1}},{L("pilih",48.73)});\ntl.to("#pl-a",{{opacity:1,duration:.2}},{L("pilih",49.35)});\n'
   + pop("#pl-k", L("pilih", 49.45), 1.6) + f'tl.fromTo("#pl-k",{{y:0}},{{y:14,duration:.28,yoyo:true,repeat:5,ease:"sine.inOut",immediateRender:false}},{L("pilih",49.85)});\n')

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
KEY_RED = {"bantah", "panas,", "bimbang.", "sesat?", "membantah?", "seorang?", "menyeleweng."}
KEY_BLUE = {"12", "sokong.", "betul?", "RUU", "Ahli", "Sunnah", "Wal", "Jamaah?", "Wal Jamaah?", "Asyairah", "Maturidiah.", "memperkukuh"}
color = lambda t: RED if t in KEY_RED else BLUE2 if t in KEY_BLUE else None
LINES = """12 mufti sokong.|Seorang mufti bantah|secara terbuka.|Siapa yang betul?|Tahun 2024,|kerajaan bentang|RUU Mufti Wilayah Persekutuan.|Yang jadi panas,|satu takrifan:|Siapa Ahli Sunnah Wal Jamaah?|Dari segi akidah,|RUU ini sebut dua aliran:|Asyairah dan Maturidiah.|Penyokongnya kata,|ini akan memperkukuh|institusi agama|dan membendung|ajaran menyeleweng.|Tapi Mufti Perlis,|Dr MAZA, bimbang.|Macam mana dengan orang Islam|yang tak ikut dua aliran ini?|Adakah mereka akan|dianggap sesat?|Kemudian,|Raja Perlis pula bertitah:|Baginda tidak berkenan|nama Majlis Raja-Raja|digunakan untuk|menyokong RUU ini.|Kalau ramai itu tanda betul,|kenapa masih ada|yang membantah?|Kalau seorang itu yang betul,|kenapa 12 lagi tak setuju?|Anda dengan yang 12|atau yang seorang?""".split("|")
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
        special = ST["titah"] <= w["start"] < ST["ramai"]  # royal decree: no red/blue sides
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
RED_BEATS = [(1.7, .8), (4.7, 0), (9.75, .8), (10.8, 0), (23.8, .75), (31.6, 0), (43.3, .85), (46.8, .6)]
BLUE_BEATS = [(9.75, .3), (10.8, 1), (23.8, .25), (26.9, .8), (39.6, 1), (43.3, .3), (46.8, 1)]
INDEX = f"""<!doctype html>
<html lang="ms">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/lib/gsap.min.js"></script>
<script src="assets/lib/topojson-client.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#030407; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"Inter",sans-serif; }}
#bg {{ position:absolute; inset:0; background:radial-gradient(ellipse 120% 60% at 50% 0%,#0f1a3a 0,#070a14 50%,#030407 100%); }}
#grid {{ position:absolute; inset:0; background-image:linear-gradient(rgba(255,255,255,.03) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.03) 2px,transparent 2px); background-size:54px 54px; }}
.blob {{ position:absolute; width:1100px; height:1100px; border-radius:50%; }}
#b-blue {{ left:-300px; top:240px; background:radial-gradient(circle,rgba(47,107,255,.4),transparent 62%); }}
#b-red {{ left:300px; top:360px; background:radial-gradient(circle,rgba(201,60,69,.5),transparent 62%); opacity:0; }}
#world {{ position:absolute; inset:0; }} #world-in {{ position:absolute; inset:0; opacity:0; }} #gl {{ position:absolute; inset:0; width:1080px; height:1920px; display:block; }}
#shade {{ position:absolute; inset:0; background:linear-gradient(rgba(3,5,14,.88) 0,rgba(3,5,14,.35) 24%,rgba(3,5,14,0) 34%,rgba(3,5,14,0) 52%,rgba(3,5,14,.72) 72%,rgba(3,5,14,.96) 88%); }}
.mpin {{ position:absolute; width:0; height:0; }} .mpin i {{ position:absolute; border-radius:50%; }}
.mpin .dot {{ left:-12px; top:-12px; width:24px; height:24px; background:#fff; box-shadow:0 0 0 6px #2f6bff,0 0 30px #2f6bff; }} .mpin.red .dot {{ box-shadow:0 0 0 6px #e5484d,0 0 30px #e5484d; }}
.mpin .ring {{ left:-20px; top:-20px; width:40px; height:40px; border:3px solid #a9c2ff; }} .mpin.red .ring {{ border-color:#ff8a8d; }}
.mpin b {{ position:absolute; left:34px; top:-25px; font:900 34px "Inter"; line-height:50px; letter-spacing:2px; color:#fff; white-space:nowrap; background:rgba(5,8,20,.86); padding:0 18px; border-radius:12px; }}
.mpin.below b {{ left:-150px; width:300px; top:140px; text-align:center; background:none; font-size:54px; letter-spacing:6px; text-shadow:0 3px 20px #000,0 0 40px #000; }} .mpin.up b {{ left:-90px; top:-90px; }}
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
    <div id="world-in"><canvas id="gl" width="1080" height="1920"></canvas><div id="shade"></div><div id="pins"></div></div>
  </div>
  <div id="vig" data-layout-ignore></div>
  <div id="topbar"><i></i>RUU MUFTI · ISU SEMASA</div>
  <div id="clk">12 LAWAN 1</div>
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
tl.to("#clk",{{opacity:0,duration:.25}},31.55);
tl.to("#clk",{{opacity:1,duration:.25}},39.3);
tl.to("#clk",{{scale:1.2,duration:.16,yoyo:true,repeat:1}},48.9);
window.__timelines["main"] = tl;
</script>
<script type="module" src="assets/world.js"></script>
</body>
</html>
"""
for sid, st, du in SCENES: open(os.path.join(ROOT, "compositions", f"{sid}.html"), "w").write(scene_file(sid, du, S[sid]))
open(os.path.join(ROOT, "compositions", "captions.html"), "w").write(CAP)
open(os.path.join(ROOT, "index.html"), "w").write(INDEX)
print("ok", len(groups), "caption lines; longest", max(len(l) for l in LINES))
