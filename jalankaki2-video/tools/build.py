#!/usr/bin/env python3
"""Build index.html + compositions/*.html for jalankaki2-video ("Jalan atau Lari? Part 2").

Hybrid look: READOUT (siber-video) dark screen, HUD, mono captions, glitch cuts + satellite "feeds" (Esri plates in
assets/maps, stitched by tools/stitch_map.py). A persistent BEKALAN GAS meter (index.html) fills one segment per buyer.
Times come from the voiceover transcript (assets/transcript.raw.json); every beat lands on its word.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda *p: os.path.join(ROOT, *p)
VO_LEN = 56.96
TOTAL = 60.0

# ---------------------------------------------------------------- words
FIX = {"wafiyya": "Wafiyya", "8": "8"}
raw = json.load(open(A("assets", "transcript.raw.json")))
WORDS = []
for w in raw:
    t = w["text"].strip()
    if t.startswith("-") and WORDS:  # "gila" "-gila" -> "gila-gila"
        WORDS[-1]["text"] += t; WORDS[-1]["end"] = w["end"]; continue
    WORDS.append(dict(text=FIX.get(t, t), start=w["start"], end=w["end"]))

def T(word, n=0):
    """Absolute start of the n-th word starting with `word` (case-insensitive, punctuation ignored; "=x" = exact)."""
    c = 0
    for w in WORDS:
        k = re.sub(r"[^\w-]", "", w["text"].lower())
        if (k == word[1:].lower()) if word.startswith("=") else k.startswith(word.lower()):
            if c == n: return w["start"]
            c += 1
    raise KeyError(word)

SCENES = [  # id, start, duration, accent
    ("hook", 0.0, 4.3, "hot"),
    ("ma", 4.25, 7.5, "ice"),
    ("menteri", 11.7, 7.95, "ice"),
    ("ftaa", 19.6, 7.4, "warm"),
    ("keputusan", 26.95, 6.8, "hot"),
    ("bapa", 33.7, 7.15, "hot"),
    ("sistem", 40.8, 10.7, "warm"),
    ("poll", 51.45, 8.55, "ice"),
]
START = {s: st for s, st, _, _ in SCENES}
def lt(sid, word, n=0, d=0.0): return round(T(word, n) - START[sid] + d, 3)  # local time in a scene

COL = {"ice": "#5ad1ff", "warm": "#ff9a3c", "hot": "#ff3b30"}

BASE_CSS = r"""
#root { position:absolute; inset:0; color:#e9eef3; font-family:"Inter",sans-serif; }
#root .hud { position:absolute; left:80px; right:80px; top:196px; height:36px; font:500 28px "JetBrains Mono",monospace; letter-spacing:3px; color:#6b7785; }
#root .hud .l { position:absolute; left:0; top:0; } #root .hud .r { position:absolute; right:0; top:0; text-align:right; }
#root .title { position:absolute; left:80px; right:80px; font-family:"Inter",sans-serif; font-weight:900; font-size:116px; letter-spacing:-4px; line-height:.94; }
#root .mono { font-family:"JetBrains Mono",monospace; }
#root .ice { color:#5ad1ff; } #root .warm { color:#ff9a3c; } #root .hot { color:#ff3b30; } #root .dim { color:#6b7785; }
#root .tag { display:inline-block; font:700 28px "JetBrains Mono",monospace; letter-spacing:4px; padding:10px 18px; border:3px solid currentColor; border-radius:8px; background:rgba(7,9,12,.8); white-space:nowrap; }
#root .stamp { display:inline-block; font:900 96px "Inter",sans-serif; letter-spacing:-2px; color:#ff3b30; border:9px solid #ff3b30; border-radius:16px; padding:6px 30px; transform:rotate(-9deg); background:rgba(7,9,12,.85); }
#root .feed { position:absolute; left:80px; width:920px; border-radius:16px; overflow:hidden; border:2px solid #2a3440; background:#0b0f14; }
#root .feed img.map { position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; }
#root .feed .fx { position:absolute; inset:0; background:repeating-linear-gradient(0deg,rgba(0,0,0,.18) 0 2px,transparent 2px 5px), radial-gradient(ellipse at 50% 50%,transparent 55%,rgba(7,9,12,.75)); }
#root .feed .lab { position:absolute; left:18px; top:14px; font:700 28px "JetBrains Mono",monospace; letter-spacing:3px; color:#e9eef3; background:rgba(7,9,12,.7); padding:4px 12px; border-radius:6px; }
#root .feed .lab b { color:#ff3b30; }
#root .feed .cr { position:absolute; width:40px; height:40px; border-color:#e9eef3; border-style:solid; opacity:.7; }
#root .feed .src { position:absolute; right:14px; bottom:10px; font:500 18px "JetBrains Mono",monospace; color:rgba(233,238,243,.6); }
#root .pin { position:absolute; width:0; height:0; }
#root .pin .d { position:absolute; left:-14px; top:-14px; width:28px; height:28px; border-radius:50%; border:5px solid #07090c; }
#root .pin .r { position:absolute; left:-46px; top:-46px; width:92px; height:92px; border-radius:50%; border:4px solid; opacity:0; }
#root .pin .t { position:absolute; white-space:nowrap; font:700 28px "JetBrains Mono",monospace; letter-spacing:2px; background:rgba(7,9,12,.86); padding:6px 12px; border-radius:8px; border:2px solid #2a3440; }
"""
CORNERS = ('<i class="cr" style="left:10px;top:10px;border-width:3px 0 0 3px"></i><i class="cr" style="right:10px;top:10px;border-width:3px 3px 0 0"></i>'
           '<i class="cr" style="left:10px;bottom:10px;border-width:0 0 3px 3px"></i><i class="cr" style="right:10px;bottom:10px;border-width:0 3px 3px 0"></i>')
SAT = "Esri, Maxar, Earthstar Geographics"
def pin(pid, x, y, col, label="", lx=24, ly=-22):
    t = f'<div class="t" style="left:{lx}px;top:{ly}px;color:{col}">{label}</div>' if label else ""
    return (f'<div class="pin" id="{pid}" style="left:{x}px;top:{y}px"><div class="r" id="{pid}r" style="border-color:{col}"></div>'
            f'<div class="d" style="background:{col};box-shadow:0 0 0 3px {col},0 0 24px {col}"></div>{t}</div>')
PING = 'const ping=(s,t)=>tl.fromTo(s,{scale:.3,opacity:.95},{scale:1.9,opacity:0,duration:.9,ease:"power2.out"},t);'
POP = 'const pop=(s,t,o={})=>tl.from(s,Object.assign({opacity:0,y:40,duration:.4,ease:"back.out(1.8)"},o),t);'
SLAM = 'const slam=(s,t)=>tl.from(s,{opacity:0,scale:1.45,duration:.24,ease:"power4.out"},t);'
JS0 = PING + POP + SLAM


# ---------------------------------------------------------------- scenes for "Jalan atau Lari? Part 2"
S = {}
PH = "assets/photos/"
EXTRA_CSS = r"""
#root .photo { position:absolute; left:80px; width:920px; border-radius:16px; overflow:hidden; border:2px solid #2a3440; background:#0b0f14; }
#root .photo img.im { position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; }
#root .photo .lab { position:absolute; left:16px; top:14px; font:700 26px "JetBrains Mono",monospace; letter-spacing:2px; background:rgba(7,9,12,.78); padding:5px 12px; border-radius:6px; }
#root .photo .cr { position:absolute; right:12px; bottom:10px; font:500 20px "JetBrains Mono",monospace; color:rgba(233,238,243,.85); background:rgba(7,9,12,.6); padding:3px 8px; border-radius:5px; }
#root .row { display:flex; align-items:center; gap:24px; padding:22px 28px; margin-bottom:18px; border-radius:16px; border:3px solid #2a3440; background:rgba(16,21,30,.94); font:800 46px "Inter",sans-serif; letter-spacing:-1px; }
#root .row .k { flex:none; width:66px; height:66px; border-radius:50%; display:flex; align-items:center; justify-content:center; font:800 38px "JetBrains Mono",monospace; color:#07090c; }
#root .row small { display:block; font:500 28px "JetBrains Mono",monospace; color:#aab4c0; letter-spacing:0; margin-top:6px; }
#root .note { font:500 28px "JetBrains Mono",monospace; color:#8a95a3; }
"""
BASE_CSS += EXTRA_CSS

# 1 HOOK: the race clip (faces blurred), map inset of the UPNM track, UPDATE stamp
S["hook"] = dict(css="", html=f"""
<div class="hud"><span>JDP SIRI 3 · UPNM</span><span class="r hot">● PART 2 · UPDATE</span></div>
<div class="title" style="top:250px">JALAN<br><span class="hot">ATAU LARI?</span></div>
<div class="photo" id="p1" style="top:500px;height:640px"><img class="im" id="p1i" src="{PH}klip-kabur.jpg" alt="" style="object-position:50% 45%">
 <div class="lab hot">● KLIP TULAR · PART 1</div>
 <div id="ins" style="position:absolute;right:16px;top:64px;width:270px;height:190px;border:3px solid #e9eef3;border-radius:10px;overflow:hidden;transform:rotate(3deg)">
  <img src="assets/maps/upnm-dekat.jpg" alt="" style="width:100%;height:100%;object-fit:cover;object-position:52% 45%">
  <svg viewBox="0 0 270 190" style="position:absolute;left:0;top:0;width:100%;height:100%"><ellipse id="insr" cx="138" cy="86" rx="34" ry="22" fill="none" stroke="#ff3b30" stroke-width="4"/></svg>
  <div style="position:absolute;left:0;right:0;bottom:0;font:700 20px 'JetBrains Mono',monospace;background:rgba(7,9,12,.8);padding:4px 8px">SAT · TREK UPNM</div></div>
 <div class="cr">Klip: WORLD OF BUZZ · Esri</div></div>
<div id="up" style="position:absolute;left:60px;top:1040px"><span class="stamp" style="color:#ff9a3c;border-color:#ff9a3c;font-size:84px">UPDATE</span></div>
""", js=JS0 + f"""
tl.fromTo("#p1i",{{scale:1.0}},{{scale:1.12,duration:4.3,ease:"none"}},0);
tl.from("#ins",{{opacity:0,scale:.4,rotation:-20,duration:.35,ease:"back.out(1.8)"}},{lt("hook","lumba")});
tl.fromTo("#insr",{{scale:.3,opacity:0,svgOrigin:"138 86"}},{{scale:1,opacity:1,duration:.4,svgOrigin:"138 86",ease:"back.out(2)"}},{lt("hook","lumba")+0.3});
tl.from("#up",{{opacity:0,scale:2.4,duration:.22,ease:"power4.in"}},{lt("hook","update")-0.2});
tl.to("#up",{{x:8,duration:.04,yoyo:true,repeat:5,ease:"none"}},{lt("hook","update")+0.05});
""")

# 2 MA: apology, shoes, not the organiser
S["ma"] = dict(css="", html=f"""
<div class="hud"><span>OLAHRAGA MALAYSIA</span><span class="r ice">● 30 NOV</span></div>
<div class="title" id="t2" style="top:250px;font-size:104px">MINTA<br><span class="ice">MAAF</span></div>
<div class="photo" id="p2" style="top:500px;height:460px"><img class="im" id="p2i" src="{PH}ma-jumpa.jpg" alt="" style="object-position:40% 30%">
 <div class="lab ice">SU AGUNG MA · NURHAYATI KARIM</div><div class="cr">Foto: NST</div></div>
<div style="position:absolute;left:80px;right:80px;top:985px;display:flex;gap:16px;flex-wrap:wrap">
 <span class="tag ice" id="g1">✔ MINTA MAAF</span><span class="tag ice" id="g2">✔ KASUT BARU</span><span class="tag warm" id="g3">BUKAN PENGANJUR</span></div>
""", js=JS0 + f"""
pop("#t2",0.15); tl.from("#p2",{{opacity:0,y:50,duration:.4,ease:"power3.out"}},0.25);
tl.fromTo("#p2i",{{scale:1.0}},{{scale:1.1,duration:7.5,ease:"none"}},0);
pop("#g1",{lt("ma","maaf")-0.1},{{scale:.6,y:0}}); pop("#g2",{lt("ma","kasut")-0.1},{{scale:.6,y:0}}); slam("#g3",{lt("ma","bukan")-0.05});
""")

# 3 MENTERI: the national-team jacket
S["menteri"] = dict(css="", html=f"""
<div class="hud"><span>MENTERI BELIA &amp; SUKAN</span><span class="r ice">● JAKET KONTINJEN</span></div>
<div class="title" id="t3" style="top:250px;font-size:96px">JAKET<br><span class="ice">MALAYSIA</span></div>
<div class="photo" id="p3" style="top:500px;height:520px"><img class="im" id="p3i" src="{PH}menteri-jaket.jpg" alt="" style="object-position:40% 45%">
 <div class="lab ice">DR TAUFIQ JOHARI · KBS</div><div class="cr">Foto: Instagram @taufiqjohari</div></div>
<div id="h3" style="position:absolute;left:80px;top:1050px"><span class="tag ice">HARAPAN: WAKILI NEGARA SATU HARI NANTI</span></div>
""", js=JS0 + f"""
pop("#t3",{lt("menteri","menteri")-0.1}); tl.from("#p3",{{opacity:0,y:50,duration:.4,ease:"power3.out"}},0.2);
tl.fromTo("#p3i",{{scale:1.0,transformOrigin:"42% 70%"}},{{scale:1.35,transformOrigin:"42% 70%",duration:4.0,ease:"power1.inOut"}},{lt("menteri","jaket")});
pop("#h3",{lt("menteri","harapnya")-0.1},{{x:-60,y:0}});
tl.to("#h3 .tag",{{boxShadow:"0 0 30px rgba(90,209,255,.7)",duration:.3,yoyo:true,repeat:3}},{lt("menteri","negara")});
""")

# 4 FTAA: error admitted, chief judge suspended
S["ftaa"] = dict(css="", html=f"""
<div class="hud"><span>OLAHRAGA WP (FTAA)</span><span class="r warm">▲ 30 NOV</span></div>
<div class="title" id="t4" style="top:250px;font-size:96px">KESILAPAN<br><span class="warm">DIAKUI</span></div>
<div style="position:absolute;left:80px;right:80px;top:540px">
 <div class="row" id="r41" style="border-color:#ff9a3c"><div class="k" style="background:#ff9a3c">!</div><div>Kesilapan pengadilan<small>diakui jawatankuasa penganjur</small></div></div>
 <div class="row" id="r42" style="border-color:#ff3b30"><div class="k" style="background:#ff3b30">✕</div><div>Ketua hakim jalan kaki<small>digantung serta-merta</small></div></div>
</div>
<div id="s4" style="position:absolute;left:0;right:0;top:880px;text-align:center"><span class="stamp">DIGANTUNG</span></div>
<div id="n4" style="position:absolute;left:80px;top:1080px" class="note">sementara siasatan · bukan keputusan muktamad</div>
""", js=JS0 + f"""
pop("#t4",{lt("ftaa","mengaku")-0.15});
pop("#r41",{lt("ftaa","kesilapan")-0.15},{{x:-70,y:0}}); pop("#r42",{lt("ftaa","ketua")-0.15},{{x:70,y:0}});
tl.from("#s4",{{opacity:0,scale:2.4,duration:.22,ease:"power4.in"}},{lt("ftaa","digantung")});
tl.to("#s4",{{x:8,duration:.04,yoyo:true,repeat:5,ease:"none"}},{lt("ftaa","digantung")+0.22});
tl.from("#n4",{{opacity:0,duration:.3}},{lt("ftaa","sementara")});
""")

# 5 KEPUTUSAN: the result still stands
S["keputusan"] = dict(css="", html=f"""
<div class="hud"><span>KEPUTUSAN 800M B9</span><span class="r hot">▲ MASIH KEKAL</span></div>
<div class="title" id="t5" style="top:250px;font-size:104px">TAPI<br><span class="hot">KEPUTUSAN?</span></div>
<div style="position:absolute;left:80px;right:80px;top:540px">
 <div class="row" id="r51"><div class="k" style="background:#e9eef3">1</div><div style="color:#ff9a3c">BAJU OREN<small>muka dikabur · tidak dinamakan</small></div></div>
 <div class="row" id="r52" style="opacity:.55"><div class="k" style="background:#6b7785">2</div><div>—</div></div>
 <div class="row" id="r53" style="border-color:#5ad1ff"><div class="k" style="background:#5ad1ff">3</div><div class="ice">WAFIYYA<small>tidak berubah</small></div></div>
</div>
<div id="s5" style="position:absolute;right:70px;top:930px"><span class="stamp" style="font-size:64px">MASIH KEKAL</span></div>
<div id="n5" style="position:absolute;left:80px;right:80px;top:1100px" class="note">FTAA: "dipersetujui keputusan asal kekal"</div>
""", js=JS0 + f"""
pop("#t5",{lt("keputusan","tapi")-0.1});
["#r51","#r52","#r53"].forEach((s,i)=>pop(s,{lt("keputusan","keputusan")}+i*0.12,{{x:-60,y:0}}));
tl.from("#s5",{{opacity:0,scale:2.4,duration:.22,ease:"power4.in"}},{lt("keputusan","masih")});
tl.to("#r53",{{boxShadow:"0 0 34px rgba(90,209,255,.55)",duration:.3,yoyo:true,repeat:5}},{lt("keputusan","kekal")});
pop("#n5",{lt("keputusan","persatuan",1)-0.1});
""")

# 6 BAPA: "bila masa saya setuju?"
S["bapa"] = dict(css="", html=f"""
<div class="hud"><span>BAPA WAFIYYA · FACEBOOK</span><span class="r hot">▲ 1 DIS</span></div>
<div class="title" id="t6" style="top:250px;font-size:100px">“BILA MASA<br><span class="hot">SAYA SETUJU?”</span></div>
<div class="photo" id="p6" style="top:520px;height:230px"><img class="im" src="{PH}post-bapa.jpg" alt="" style="object-fit:contain;background:#16181c"><div class="cr">Tangkapan: SAYS</div></div>
<div style="position:absolute;left:80px;right:80px;top:790px">
 <div class="row" id="r61" style="border-color:#ff3b30;font-size:40px;padding:18px 26px"><div class="k" style="background:#ff3b30;width:56px;height:56px;font-size:32px">1</div>Tarik balik kenyataan</div>
 <div class="row" id="r62" style="border-color:#ff3b30;font-size:40px;padding:18px 26px"><div class="k" style="background:#ff3b30;width:56px;height:56px;font-size:32px">2</div>Minta maaf secara terbuka</div>
</div>
""", js=JS0 + f"""
tl.from("#p6",{{opacity:0,y:40,duration:.35,ease:"power3.out"}},{lt("bapa","bapak")-0.1});
tl.from("#t6",{{opacity:0,scale:1.35,duration:.26,ease:"power4.out"}},{lt("bapa","bila")-0.05});
tl.to("#t6",{{x:8,duration:.04,yoyo:true,repeat:5,ease:"none"}},{lt("bapa","setuju",1)});
pop("#r61",{lt("bapa","kenyataan")-0.15},{{x:-60,y:0}}); pop("#r62",{lt("bapa","maaf",1)-0.3},{{x:-60,y:0}});
""")

# 7 SISTEM: status map of the UPNM track
S["sistem"] = dict(css="", html=f"""
<div class="hud"><span>SETAKAT 2 DIS</span><span class="r warm">● STATUS KES</span></div>
<div class="title" id="t7a" style="top:250px;font-size:104px">STATUS<br><span class="warm">KES</span></div>
<div class="title" id="t7b" style="top:250px;font-size:92px;opacity:0">YANG KENA<br>BETULKAN: <span class="warm">SISTEM</span></div>
<div class="photo" id="p7" style="top:520px;height:560px"><img class="im" id="p7i" src="assets/maps/upnm-luas.jpg" alt="" style="object-position:50% 48%">
 <svg width="920" height="560" style="position:absolute;left:0;top:0">
  <g stroke-width="4" stroke-dasharray="10 8" fill="none">
   <path id="l71" d="M 477 278 L 210 112" stroke="#5ad1ff" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>
   <path id="l72" d="M 477 278 L 740 112" stroke="#5ad1ff" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>
   <path id="l73" d="M 477 278 L 477 440" stroke="#ff3b30" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/></g>
  <circle id="pin7" cx="477" cy="278" r="16" fill="#ff9a3c" stroke="#07090c" stroke-width="5"/>
  <circle id="pin7r" cx="477" cy="278" r="40" fill="none" stroke="#ff9a3c" stroke-width="4" opacity="0"/></svg>
 <div class="tag ice" id="c71" style="position:absolute;left:40px;top:72px">✔ SALAH DIAKUI</div>
 <div class="tag ice" id="c72" style="position:absolute;right:30px;top:72px">✔ HAKIM DIGANTUNG</div>
 <div class="tag hot" id="c73" style="position:absolute;left:260px;top:440px">✕ KEDUDUKAN SAMA</div>
 <div class="lab warm">● SAT-FEED · UPNM</div><div class="cr">Satelit: Esri, Maxar</div></div>
<div id="n7" style="position:absolute;left:80px;top:1100px" class="note">peserta lain pun budak · muka dikabur</div>
""", js=JS0 + f"""
pop("#t7a",0.15); tl.from("#p7",{{opacity:0,y:50,duration:.4,ease:"power3.out"}},0.2);
tl.fromTo("#p7i",{{scale:1.3,transformOrigin:"52% 50%"}},{{scale:1.0,transformOrigin:"52% 50%",duration:1.4,ease:"power2.out"}},0.2);
tl.fromTo("#pin7r",{{opacity:.9,scale:.4,svgOrigin:"477 278"}},{{opacity:0,scale:1.6,svgOrigin:"477 278",duration:.9,repeat:4,ease:"power2.out"}},0.9);
tl.to("#l71",{{strokeDashoffset:0,duration:.4}},{lt("sistem","salah")}); pop("#c71",{lt("sistem","salah")+0.2},{{scale:.6,y:0}});
tl.to("#l72",{{strokeDashoffset:0,duration:.4}},{lt("sistem","hakim",1)}); pop("#c72",{lt("sistem","hakim",1)+0.2},{{scale:.6,y:0}});
tl.to("#l73",{{strokeDashoffset:0,duration:.4}},{lt("sistem","kedudukan")}); slam("#c73",{lt("sistem","kedudukan")+0.3});
tl.from("#n7",{{opacity:0,duration:.3}},{lt("sistem","peserta")});
tl.to("#t7a",{{opacity:0,duration:.2}},{lt("sistem","betulkan")-0.25});
tl.to("#t7b",{{opacity:1,duration:.01}},{lt("sistem","betulkan")-0.05}); tl.from("#t7b",{{scale:1.3,duration:.26,ease:"power4.out"}},{lt("sistem","betulkan")-0.05});
""")

# 8 POLL: CUKUP or TUKAR; the CTA is on screen (the voice stops at "ditukar?")
S["poll"] = dict(css=r"""
#root .btn { width:520px; height:150px; border:4px solid; border-radius:18px; display:flex; align-items:center; justify-content:center; font:800 76px "JetBrains Mono",monospace; background:rgba(16,21,30,.94); }
""", html=f"""
<div class="hud"><span>MAAF · KASUT · JAKET</span><span class="r ice">● KOMEN ↓</span></div>
<div class="title" id="t8" style="top:250px;font-size:104px">CUKUP<br><span class="ice">ATAU TUKAR?</span></div>
<img id="pst" src="{PH}poster-pemenang.jpg" alt="" style="position:absolute;right:80px;top:500px;width:250px;border-radius:12px;border:2px solid #2a3440;transform:rotate(4deg)">
<div style="position:absolute;left:80px;top:540px;display:flex;flex-direction:column;gap:24px">
 <div class="btn" id="bc" style="border-color:#5ad1ff;color:#5ad1ff">CUKUP</div>
 <div class="btn" id="bt" style="border-color:#ff3b30;color:#ff3b30">TUKAR</div></div>
<div id="cta" style="position:absolute;left:80px;top:930px"><div class="mono" style="font-size:34px;font-weight:700;color:#aab4c0;letter-spacing:2px">TULIS SATU PERKATAAN</div>
 <div class="mono" id="dn" style="font-size:64px;font-weight:800;margin-top:10px">⬇ KOMEN ⬇</div></div>
<div style="position:absolute;right:80px;top:880px;font:500 22px 'JetBrains Mono',monospace;color:#9aa5b3">Poster: FB bapa via SAYS</div>
""", js=JS0 + f"""
pop("#t8",0.15); tl.from("#pst",{{opacity:0,rotation:-15,scale:.6,duration:.4,ease:"back.out(1.8)"}},0.4);
pop("#bc",{lt("poll","cukup")-0.15},{{scale:.6,y:0}});
tl.to("#bc",{{backgroundColor:"#5ad1ff",color:"#07090c",duration:.12}},{lt("poll","cukup")}); tl.to("#bc",{{backgroundColor:"rgba(16,21,30,.94)",color:"#5ad1ff",duration:.1}},{lt("poll","cukup")+0.7});
pop("#bt",{lt("poll","atau")-0.15},{{scale:.6,y:0}});
tl.to("#bt",{{backgroundColor:"#ff3b30",color:"#07090c",duration:.12}},{lt("poll","ditukar")}); tl.to("#bt",{{backgroundColor:"rgba(16,21,30,.94)",color:"#ff3b30",duration:.1}},{lt("poll","ditukar")+0.7});
pop("#cta",{lt("poll","ditukar")+0.5});
tl.to("#dn",{{y:16,duration:.35,yoyo:true,repeat:5,ease:"sine.inOut"}},{lt("poll","ditukar")+1.0});
tl.to("#bc,#bt",{{scale:1.05,duration:.3,yoyo:true,repeat:3,ease:"sine.inOut",stagger:.15}},{lt("poll","ditukar")+1.2});
""")
def scene_file(sid, dur, d):
    return f"""<template>
<style>{BASE_CSS}{d['css']}</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920" data-start="0" data-duration="{dur}">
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

# ---------------------------------------------------------------- CAPTIONS (READOUT: typed mono words)
def accent(t):
    for sid, st, du, c in reversed(SCENES):
        if t >= st - 0.05: return COL[c]
    return COL["warm"]
MAXC = 24
def L(ws): return len(" ".join(x["text"] for x in ws))
def split_bal(ws):
    if L(ws) <= MAXC or len(ws) == 1: return [ws]
    best = min(range(1, len(ws)), key=lambda k: max(L(ws[:k]), L(ws[k:])) + (8 if ws[k-1]["text"].lower() in ("di", "ke", "dan", "yang") else 0))
    return split_bal(ws[:best]) + split_bal(ws[best:])
sents, cur = [], []
for i, w in enumerate(WORDS):
    cur.append(w); nxt = WORDS[i+1] if i + 1 < len(WORDS) else None
    if nxt is None or re.search(r"[.?]$", w["text"]) or nxt["start"] - w["end"] > 0.35:
        sents.append(cur); cur = []
groups = []
for snt in sents:
    if L(snt) <= MAXC: groups.append(snt); continue
    clauses, c = [], []
    for w in snt:
        c.append(w)
        if w["text"].endswith(","): clauses.append(c); c = []
    if c: clauses.append(c)
    pack = []
    for cl in clauses:
        if pack and L(pack + cl) <= MAXC: pack = pack + cl
        else:
            if pack: groups.extend(split_bal(pack))
            pack = cl
    if pack: groups.extend(split_bal(pack))
cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    g0 = max(0.1, g[0]["start"] - 0.05)
    nxt0 = groups[gi+1][0]["start"] - 0.05 if gi + 1 < len(groups) else TOTAL - 0.1
    g1 = min(g[-1]["end"] + 0.45, nxt0)
    spans = "".join(f'<span class="w" id="cap-{gi}-{wi}">{w["text"]}{" " if wi + 1 < len(g) else ""}</span>' for wi, w in enumerate(g))
    cap_html.append(f'<div class="grp" id="cap-{gi}"><span class="box">{spans}<span class="cur" id="cap-{gi}-c">▌</span></span></div>')
    js = [f'tl.set("#cap-{gi}-{wi}",{{display:"none"}},0);' for wi in range(len(g))]
    js.append(f'tl.set("#cap-{gi}",{{opacity:1,visibility:"visible"}},{g0:.3f});')
    for wi, w in enumerate(g):
        js.append(f'tl.set("#cap-{gi}-{wi}",{{display:"inline",color:"{accent(w["start"])}"}},{max(g0, w["start"] - 0.03):.3f});')
        if wi + 1 < len(g): js.append(f'tl.set("#cap-{gi}-{wi}",{{color:"#e9eef3"}},{g[wi+1]["start"] - 0.03:.3f});')
    js.append(f'tl.set("#cap-{gi}-c",{{color:"{accent(g[0]["start"])}"}},{g0:.3f});')
    k, on = g0 + 0.4, False
    while k < g1 - 0.1:
        js.append(f'tl.set("#cap-{gi}-c",{{opacity:{1 if on else 0}}},{k:.3f});'); on = not on; k += 0.4
    js.append(f'tl.to("#cap-{gi}",{{opacity:0,duration:.1}},{g1 - 0.1:.3f});tl.set("#cap-{gi}",{{opacity:0,visibility:"hidden"}},{g1:.3f});')
    cap_js.append("".join(js))
CAP = f"""<template>
<style>
#root {{ position:absolute; inset:0; }}
#root .grp {{ position:absolute; left:80px; right:80px; top:1196px; text-align:left; opacity:0; visibility:hidden; }}
#root .box {{ display:inline-block; white-space:pre; font:700 46px "JetBrains Mono",monospace; color:#e9eef3; background:rgba(7,9,12,.84); border:2px solid #2a3440; border-radius:12px; padding:16px 26px; line-height:1.15; }}
#root .w {{ display:none; }} #root .cur {{ margin-left:6px; }}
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

# ---------------------------------------------------------------- INDEX (texture, glows, glitch, audio)
CUTS = [st for _, st, _, _ in SCENES[1:]]
hosts = "\n".join(f'  <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{du}" '
                  f'data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920"></div>' for sid, st, du, _ in SCENES)
glow_js = []
prev = None
for sid, st, du, c in SCENES:
    if c != prev:
        for g in ("ice", "warm", "hot"):
            glow_js.append(f'tl.to("#g-{g}",{{opacity:{1 if g == c else 0},duration:.4}},{max(0, st - 0.1):.2f});')
    prev = c
INDEX = f"""<!doctype html>
<html lang="ms">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/lib/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#07090c; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; }}
#bg {{ position:absolute; inset:0; background:#07090c; }}
#dots {{ position:absolute; inset:0; background-image:radial-gradient(circle,rgba(255,255,255,.07) 1.6px,transparent 2px); background-size:36px 36px; }}
.glow {{ position:absolute; inset:0; opacity:0; }}
#g-ice {{ background:radial-gradient(ellipse 80% 45% at 50% 38%,rgba(90,209,255,.16),transparent 70%); }}
#g-hot {{ background:radial-gradient(ellipse 80% 45% at 50% 38%,rgba(255,59,48,.24),transparent 70%); }}
#g-warm {{ background:radial-gradient(ellipse 80% 45% at 50% 38%,rgba(255,154,60,.18),transparent 70%); }}
#scan {{ position:absolute; inset:0; background:repeating-linear-gradient(0deg,rgba(255,255,255,.03) 0 2px,transparent 2px 6px); z-index:20; }}
#vig {{ position:absolute; inset:0; background:radial-gradient(ellipse 75% 60% at 50% 45%,transparent 55%,rgba(0,0,0,.65)); z-index:21; }}
#glitch {{ position:absolute; inset:0; z-index:22; opacity:0; }}
#glitch i {{ position:absolute; left:0; right:0; display:block; }}
#captions {{ z-index:15; display: var(--caps, block); }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
  <div id="bg" data-layout-ignore></div>
  <div id="dots" data-layout-ignore></div>
  <div class="glow" id="g-ice" data-layout-ignore></div>
  <div class="glow" id="g-hot" data-layout-ignore></div>
  <div class="glow" id="g-warm" data-layout-ignore></div>
{hosts}
  <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <div id="scan" data-layout-ignore></div>
  <div id="vig" data-layout-ignore></div>
  <div id="glitch" data-layout-ignore><i style="top:420px;height:26px;background:rgba(255,59,48,.55)"></i><i style="top:760px;height:10px;background:rgba(0,229,255,.5)"></i><i style="top:1010px;height:40px;background:rgba(255,255,255,.18)"></i><i style="top:1240px;height:8px;background:rgba(255,42,109,.6)"></i></div>
  <audio id="vo" class="clip" src="assets/voiceover.mp3" data-start="0" data-duration="{VO_LEN}" data-track-index="4" data-volume="1"></audio>
  <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.5"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.set("#glitch",{{opacity:0,x:0}},0);
{chr(10).join(glow_js)}
{json.dumps(CUTS)}.forEach(t => {{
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

os.makedirs(A("compositions"), exist_ok=True)
for sid, st, du, _ in SCENES:
    open(A("compositions", f"{sid}.html"), "w").write(scene_file(sid, du, S[sid]))
open(A("compositions", "captions.html"), "w").write(CAP)
open(A("index.html"), "w").write(INDEX)
json.dump(dict(words=WORDS, scenes=SCENES, total=TOTAL), open(A("assets", "timing.json"), "w"), ensure_ascii=False)
print("groups:", len(groups)); print(" | ".join(" ".join(w["text"] for w in g) for g in groups))
