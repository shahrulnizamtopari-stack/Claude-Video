#!/usr/bin/env python3
"""Build index.html + compositions/*.html for gas-video ("Gas Kita Jadi Rebutan").

Hybrid look: READOUT (siber-video) dark screen, HUD, mono captions, glitch cuts + satellite "feeds" (Esri plates in
assets/maps, stitched by tools/stitch_map.py). A persistent BEKALAN GAS meter (index.html) fills one segment per buyer.
Times come from the voiceover transcript (assets/transcript.raw.json); every beat lands on its word.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda *p: os.path.join(ROOT, *p)
VO_LEN = 47.92
TOTAL = 50.0

# ---------------------------------------------------------------- words
FIX = {"terhat.": "terhad.", "sign": "sain", "aircon": "aircond", "saja": "je"}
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
    ("hook", 0.0, 5.0, "warm"),
    ("jepun", 4.95, 8.3, "ice"),
    ("ai", 13.2, 9.25, "warm"),
    ("kau", 22.4, 6.05, "hot"),
    ("terhad", 28.4, 5.6, "hot"),
    ("beralah", 33.95, 10.0, "hot"),
    ("komen", 43.9, 6.1, "warm"),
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

S = {}
# ---------------------------------------------------------------- 1 HOOK: three ? pull on one gas core
S["hook"] = dict(css=r"""
#root .core { position:absolute; left:390px; top:610px; width:300px; height:300px; border-radius:50%; border:4px solid #5ad1ff;
  background:radial-gradient(circle,rgba(90,209,255,.35),rgba(90,209,255,.04) 70%); display:flex; align-items:center; justify-content:center; flex-direction:column; }
#root .core .v { font:800 92px "JetBrains Mono",monospace; color:#e9eef3; } #root .core .k { font:700 28px "JetBrains Mono",monospace; letter-spacing:6px; color:#5ad1ff; }
#root .node { position:absolute; width:180px; height:110px; margin-left:-90px; margin-top:-55px; border-radius:14px; border:3px solid #6b7785; background:rgba(7,9,12,.9);
  display:flex; align-items:center; justify-content:center; font:800 64px "JetBrains Mono",monospace; color:#6b7785; }
""", html=f"""
<div class="hud"><span class="l">BEKALAN GAS · MALAYSIA</span><span class="r warm">▲ REBUTAN</span></div>
<div class="title" id="t1" style="top:250px">GAS KITA<br><span class="warm">JADI REBUTAN</span></div>
<svg width="1080" height="1920" style="position:absolute;left:0;top:0" data-layout-ignore>
  <g stroke-width="5" stroke-dasharray="16 12" fill="none">
    <line id="l1" x1="190" y1="620" x2="430" y2="700" stroke="#6b7785"/><line id="l2" x1="890" y1="620" x2="650" y2="700" stroke="#6b7785"/>
    <line id="l3" x1="540" y1="985" x2="540" y2="910" stroke="#6b7785"/></g></svg>
<div class="core" id="core"><div class="v">GAS</div><div class="k">MALAYSIA</div></div>
<div class="node" id="n1" style="left:190px;top:620px">?</div>
<div class="node" id="n2" style="left:890px;top:620px">?</div>
<div class="node" id="n3" style="left:540px;top:985px"><span id="n3q">?</span><span id="n3k" style="display:none;color:#ff3b30">KAU</span></div>
""", js=JS0 + f"""
tl.to("#core",{{boxShadow:"0 0 60px rgba(90,209,255,.5)",duration:.5,yoyo:true,repeat:7,ease:"sine.inOut"}},0);
["#n1","#n2","#n3"].forEach((s,i)=>tl.to(s,{{y:-8,duration:.4,yoyo:true,repeat:5,ease:"sine.inOut"}},0.2+i*0.15));
tl.to("#l1,#l2,#l3",{{strokeDashoffset:-56,duration:4.6,ease:"none"}},0);
tl.to("#core",{{x:-10,duration:.08,yoyo:true,repeat:9,ease:"none"}},{lt("hook","rebutan")});
tl.to("#core",{{x:0,duration:.05}},{lt("hook","rebutan")+0.8});
tl.set("#n3q",{{display:"none"}},{lt("hook","kau",1)}); tl.set("#n3k",{{display:"inline"}},{lt("hook","kau",1)});
tl.to("#n3",{{borderColor:"#ff3b30",boxShadow:"0 0 40px rgba(255,59,48,.6)",duration:.15}},{lt("hook","kau",1)});
tl.from("#n3",{{scale:1.5,duration:.25,ease:"power4.out"}},{lt("hook","kau",1)});
tl.to("#l3",{{stroke:"#ff3b30",duration:.15}},{lt("hook","kau",1)});
tl.to("#t1",{{opacity:0,duration:.3}},4.7);
""")

# ---------------------------------------------------------------- 2 JEPUN: Bintulu -> Tokyo, 1983 -> 2048
asia = json.load(open(A("assets", "maps", "asia.json")))["points"]
bx, by = asia["bintulu"]; tx, ty = asia["tokyo"]; cx, cy = 640, 440
S["jepun"] = dict(css=r"""
#root .yr { position:absolute; right:30px; bottom:40px; text-align:right; font:800 84px "JetBrains Mono",monospace; color:#e9eef3; text-shadow:0 4px 20px #000; }
#root .yr small { display:block; font:700 28px "JetBrains Mono",monospace; letter-spacing:4px; color:#5ad1ff; margin-bottom:6px; }
""", html=f"""
<div class="hud"><span class="l">PEMBELI #1</span><span class="r ice">● KONTRAK</span></div>
<div class="title" id="t2" style="top:250px"><div class="dim" style="font-size:52px;letter-spacing:0;line-height:1">PERTAMA:</div><div class="ice" style="margin-top:10px">JEPUN</div></div>
<div class="feed" id="f2" style="top:440px;height:640px">
  <img class="map" src="assets/maps/asia.jpg" alt=""><div class="fx"></div>
  <svg width="920" height="640" style="position:absolute;left:0;top:0">
    <path id="arcU" d="M {bx} {by} Q {cx} {cy} {tx} {ty}" fill="none" stroke="#07090c" stroke-width="12" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>
    <path id="arc" d="M {bx} {by} Q {cx} {cy} {tx} {ty}" fill="none" stroke="#5ad1ff" stroke-width="6" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>
    <g id="ship"><circle r="13" fill="#e9eef3"/><circle r="22" fill="none" stroke="#5ad1ff" stroke-width="3"/></g>
  </svg>
  {pin("pb", bx, by, "#5ad1ff", "BINTULU LNG", 24, 10)}
  {pin("pt", tx, ty, "#5ad1ff", "JEPUN", 26, -20)}
  <div class="yr" id="yr"><small>BEKALAN SEJAK</small><span id="yrn">1983</span></div>
  <div style="position:absolute;right:24px;top:70px" id="c2"><span class="tag ice">+20 TAHUN</span></div>
  <div class="lab"><b>●</b> SAT-FEED · ASIA</div>{CORNERS}<div class="src">{SAT}</div>
</div>
""", js=JS0 + f"""
const P={{bx:{bx},by:{by},cx:{cx},cy:{cy},tx:{tx},ty:{ty}}}, sh={{p:0}};
const place=()=>{{const t=sh.p,u=1-t;const x=u*u*P.bx+2*u*t*P.cx+t*t*P.tx, y=u*u*P.by+2*u*t*P.cy+t*t*P.ty;
  document.querySelector("#ship").setAttribute("transform","translate("+x.toFixed(1)+","+y.toFixed(1)+")");}};
place();
pop("#t2",0.2); tl.from("#f2",{{opacity:0,scale:.94,duration:.4,ease:"power3.out"}},0.25);
tl.from("#pb",{{opacity:0,scale:0,duration:.3,ease:"back.out(2.5)"}},{lt("jepun","jepun")}); ping("#pbr",{lt("jepun","jepun")+0.2});
tl.to("#arc,#arcU",{{strokeDashoffset:0,duration:1.6,ease:"power2.inOut"}},{lt("jepun","dah")});
tl.to(sh,{{p:1,duration:1.6,ease:"power2.inOut",onUpdate:place}},{lt("jepun","dah")});
tl.from("#pt",{{opacity:0,scale:0,duration:.3,ease:"back.out(2.5)"}},{lt("jepun","dah")+1.4}); ping("#ptr",{lt("jepun","dah")+1.6});
const yr={{v:1983}}, setY=()=>document.querySelector("#yrn").textContent=Math.round(yr.v);
tl.to(yr,{{v:2026,duration:1.3,ease:"power2.out",onUpdate:setY}},{lt("jepun","40")});
tl.to(sh,{{p:0,duration:.01}},{lt("jepun","kontrak")-0.05});
tl.to(sh,{{p:1,duration:1.4,ease:"power2.inOut",onUpdate:place}},{lt("jepun","kontrak")});
slam("#c2",{lt("jepun","kontrak")});
tl.to(yr,{{v:2048,duration:.7,ease:"power2.in",onUpdate:setY}},{lt("jepun","2048")-0.5});
tl.fromTo("#yrn",{{color:"#e9eef3"}},{{color:"#5ad1ff",duration:.2}},{lt("jepun","2048")+0.2});
tl.from("#yr",{{scale:1.15,duration:.25,ease:"power4.out"}},{lt("jepun","2048")+0.2});
""")

# ---------------------------------------------------------------- 3 AI: data centres pop up all over Johor
jo = json.load(open(A("assets", "maps", "johor.json")))["points"]
DC = [(330, 150), (360, 175), (300, 190), (395, 200), (420, 160), (350, 230), (440, 240), (470, 300), (520, 330), (560, 380),
      (600, 360), (430, 430), (470, 455), (650, 400), (700, 380), (740, 420), (380, 300), (520, 260), (280, 260), (610, 300)]
dc_html = "".join(f'<i class="dc" id="dc{i}" style="left:{x}px;top:{y}px"></i>' for i, (x, y) in enumerate(DC))
S["ai"] = dict(css=r"""
#root .dc { position:absolute; width:22px; height:22px; margin:-11px 0 0 -11px; background:#ff9a3c; border:3px solid #07090c; border-radius:4px; box-shadow:0 0 18px #ff9a3c, 0 0 0 2px rgba(255,154,60,.6); }
#root .pw { position:absolute; left:80px; right:80px; top:1010px; height:0; }
#root .meterrow { display:flex; align-items:center; gap:18px; font:700 28px "JetBrains Mono",monospace; letter-spacing:3px; }
#root .bolt { flex:none; width:54px; height:54px; }
#root .track { flex:1; height:26px; border-radius:6px; background:#1b222b; border:2px solid #2a3440; overflow:hidden; }
#root .fill { height:100%; background:linear-gradient(90deg,#ff9a3c,#ff3b30); transform-origin:0 50%; }
""", html=f"""
<div class="hud"><span class="l">PEMBELI #2</span><span class="r warm">▲ PERMINTAAN NAIK</span></div>
<div class="title" id="t3" style="top:250px"><div class="dim" style="font-size:52px;letter-spacing:0;line-height:1">KEDUA:</div><div class="warm" style="margin-top:10px">SYARIKAT AI</div></div>
<div class="feed" id="f3" style="top:440px;height:540px">
  <img class="map" src="assets/maps/johor.jpg" alt="" style="object-position:50% 30%"><div class="fx"></div>
  {dc_html}
  <div style="position:absolute;right:20px;top:70px" id="c3"><span class="tag warm">PUSAT DATA</span></div>
  <div style="position:absolute;right:20px;top:140px;font:500 24px 'JetBrains Mono',monospace;color:rgba(233,238,243,.7)" id="c3b">kedudukan ilustrasi</div>
  <div class="lab"><b>●</b> SAT-FEED · JOHOR</div>{CORNERS}<div class="src">{SAT}</div>
</div>
<div class="pw" id="pw"><div class="meterrow">
  <svg class="bolt" viewBox="0 0 24 24"><path d="M13 2 4 14h7l-1 8 9-12h-7z" fill="#ff9a3c" stroke="#07090c" stroke-width="1"/></svg>
  <span>ELEKTRIK</span><div class="track"><div class="fill" id="pwf"></div></div>
  <span id="gas" style="color:#5ad1ff">= GAS</span></div></div>
""", js=JS0 + f"""
pop("#t3",0.2); tl.from("#f3",{{opacity:0,scale:.94,duration:.4,ease:"power3.out"}},0.25);
pop("#c3",{lt("ai","pusat")-0.1},{{y:0,x:30}}); tl.from("#c3b",{{opacity:0,duration:.3}},{lt("ai","pusat")+0.2});
{json.dumps(list(range(len(DC))))}.forEach(i=>tl.from("#dc"+i,{{scale:0,opacity:0,duration:.22,ease:"back.out(3)"}},{lt("ai","tumbuh")}+i*0.07));
tl.to(".dc",{{boxShadow:"0 0 30px #ff9a3c, 0 0 0 4px rgba(255,154,60,.8)",duration:.4,yoyo:true,repeat:5}},{lt("ai","johor")});
pop("#pw",{lt("ai","mesin")-0.1});
tl.fromTo("#pwf",{{scaleX:0}},{{scaleX:1,duration:1.1,ease:"power2.in"}},{lt("ai","elektrik")});
tl.to("#pw",{{x:6,duration:.04,yoyo:true,repeat:7,ease:"none"}},{lt("ai","elektrik")+1.1});
tl.from("#gas",{{opacity:0,scale:1.6,duration:.25,ease:"power4.out"}},{lt("ai","gas",2)-0.1});
""")

# ---------------------------------------------------------------- 4 KAU: the house switches on at night
S["kau"] = dict(css=r"""
#root .night { position:absolute; left:80px; right:80px; top:470px; height:560px; border-radius:16px; border:2px solid #2a3440; overflow:hidden;
  background:linear-gradient(180deg,#0b1220,#07090c); }
#root .lbl { position:absolute; font:700 28px "JetBrains Mono",monospace; letter-spacing:3px; color:#e9eef3; }
""", html=f"""
<div class="hud"><span class="l">PEMBELI #3</span><span class="r hot">● RUMAH KAU</span></div>
<div class="title" id="t4" style="top:250px"><div class="dim" style="font-size:52px;letter-spacing:0;line-height:1">KETIGA:</div><div class="hot" style="margin-top:10px">KAU.</div></div>
<div class="night" id="nt">
  <svg width="920" height="560" viewBox="0 0 920 560" style="position:absolute;left:0;top:0">
    <g id="moon" opacity="0"><circle cx="790" cy="90" r="42" fill="#e9eef3"/><circle cx="808" cy="78" r="38" fill="#0b1220"/></g>
    <g id="stars" fill="#e9eef3" opacity="0"><circle cx="120" cy="70" r="3"/><circle cx="240" cy="120" r="2"/><circle cx="640" cy="60" r="3"/><circle cx="700" cy="160" r="2"/><circle cx="420" cy="50" r="2"/></g>
    <g fill="none" stroke="#e9eef3" stroke-width="6" stroke-linejoin="round" id="house">
      <path d="M190 300 L460 120 L730 300"/><rect x="230" y="290" width="460" height="230"/><rect x="290" y="350" width="150" height="120" id="win"/><rect x="520" y="380" width="100" height="140"/></g>
    <rect x="296" y="356" width="138" height="108" fill="#ffc531" opacity="0" id="glow"/>
    <g id="bulb" opacity="0"><circle cx="365" cy="395" r="16" fill="#fff6c8"/><circle cx="365" cy="395" r="40" fill="#ffc531" opacity=".35"/></g>
    <g id="fan" transform="translate(365,440)" opacity="0"><g id="blades" fill="#07090c"><ellipse rx="34" ry="8"/><ellipse rx="8" ry="34"/></g><circle r="6" fill="#07090c"/></g>
    <g id="ac" opacity="0"><rect x="540" y="230" width="150" height="48" rx="8" fill="#e9eef3"/><g stroke="#5ad1ff" stroke-width="5" stroke-linecap="round" id="wind">
      <path d="M560 292 v34"/><path d="M600 292 v46"/><path d="M640 292 v34"/><path d="M675 292 v40"/></g></g>
  </svg>
  <div class="lbl" id="la" style="left:40px;top:470px;opacity:0">LAMPU</div>
  <div class="lbl" id="lb" style="left:40px;top:470px;opacity:0">KIPAS</div>
  <div class="lbl" id="lc" style="left:590px;top:180px;opacity:0;color:#5ad1ff">AIRCOND</div>
  <div class="lbl" id="ld" style="left:40px;top:30px;opacity:0;color:#ff3b30">SETIAP MALAM</div>
</div>
""", js=JS0 + f"""
slam("#t4",{lt("kau","kau",2)-0.1}); tl.from("#nt",{{opacity:0,y:40,duration:.4,ease:"power3.out"}},0.3);
tl.from("#house",{{opacity:0,duration:.5}},0.5);
tl.to("#glow",{{opacity:.85,duration:.15}},{lt("kau","lampu")}); tl.to("#bulb",{{opacity:1,duration:.15}},{lt("kau","lampu")}); tl.to("#la",{{opacity:1,duration:.1}},{lt("kau","lampu")});
tl.to("#bulb",{{opacity:0,duration:.2}},{lt("kau","kipas")}); tl.to("#la",{{opacity:0,duration:.1}},{lt("kau","kipas")});
tl.to("#fan",{{opacity:1,duration:.15}},{lt("kau","kipas")}); tl.to("#lb",{{opacity:1,duration:.1}},{lt("kau","kipas")});
tl.fromTo("#blades",{{rotation:0,svgOrigin:"0 0"}},{{rotation:1440,svgOrigin:"0 0",duration:4,ease:"none"}},{lt("kau","kipas")});
tl.to("#lb",{{opacity:0,duration:.1}},{lt("kau","aircond")});
tl.to("#ac",{{opacity:1,duration:.2}},{lt("kau","aircond")}); tl.to("#lc",{{opacity:1,duration:.1}},{lt("kau","aircond")});
tl.fromTo("#wind",{{y:-6,opacity:.4}},{{y:8,opacity:1,duration:.5,yoyo:true,repeat:5,ease:"sine.inOut"}},{lt("kau","aircond")});
tl.to("#moon,#stars",{{opacity:1,duration:.4}},{lt("kau","setiap")}); tl.to("#ld",{{opacity:1,duration:.1}},{lt("kau","setiap")});
""")

# ---------------------------------------------------------------- 5 TERHAD: stamp, quote, import into Pengerang
S["terhad"] = dict(css=r"""
#root .quote { position:absolute; left:80px; right:80px; top:620px; padding:24px 30px; border-left:8px solid #ff3b30; background:rgba(16,21,30,.92); border-radius:0 14px 14px 0; }
#root .quote .q { font:800 48px "Inter",sans-serif; line-height:1.1; } #root .quote .w { margin-top:12px; font:500 28px "JetBrains Mono",monospace; color:#6b7785; }
""", html=f"""
<div class="hud"><span class="l">STATUS BEKALAN</span><span class="r hot">▲ TERHAD</span></div>
<div class="title" id="t5" style="top:250px;font-size:92px">MASALAHNYA…</div>
<div id="st5" style="position:absolute;left:0;right:0;top:400px;text-align:center"><span class="stamp">TERHAD</span></div>
<div class="quote" id="q5"><div class="q">“Sumber gas negara <span class="hot">terhad</span>.”</div><div class="w">— kenyataan kerajaan, Nov 2026</div></div>
<div class="feed" id="f5" style="top:800px;height:240px">
  <img class="map" src="assets/maps/pengerang.jpg" alt=""><div class="fx"></div>
  <svg width="920" height="240" style="position:absolute;left:0;top:0"><path id="imp" d="M 40 200 Q 250 210 430 130" fill="none" stroke="#ff9a3c" stroke-width="7" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>
    <polygon id="imph" points="430,130 404,128 418,150" fill="#ff9a3c" opacity="0"/></svg>
  <div style="position:absolute;left:470px;top:80px" id="c5"><span class="tag warm">IMPORT LNG</span></div>
  <div class="lab"><b>●</b> SAT-FEED · PENGERANG, JOHOR</div>{CORNERS}<div class="src">{SAT}</div>
</div>
""", js=JS0 + f"""
pop("#t5",0.15);
tl.from("#st5",{{opacity:0,scale:2.4,duration:.22,ease:"power4.in"}},{lt("terhad","terhad")-0.2});
tl.to("#st5",{{x:10,duration:.04,yoyo:true,repeat:5,ease:"none"}},{lt("terhad","terhad")+0.05});
pop("#q5",{lt("terhad","menteri")-0.1},{{x:-60,y:0}});
tl.from("#f5",{{opacity:0,y:60,duration:.4,ease:"power3.out"}},{lt("terhad","malaysia",1)-0.1});
tl.to("#imp",{{strokeDashoffset:0,duration:1.0,ease:"power2.inOut"}},{lt("terhad","beli",1)});
tl.to("#imph",{{opacity:1,duration:.1}},{lt("terhad","beli",1)+0.95}); slam("#c5",{lt("terhad","luar")-0.1});
""")

# ---------------------------------------------------------------- 6 BERALAH: three claims on one gas
ROWS = [("ice", "JEPUN", "dah sain kontrak", "jepun", 2,
         '<rect x="8" y="4" width="40" height="52" rx="4" fill="none" stroke="#5ad1ff" stroke-width="4"/><path d="M16 18h24M16 28h24M16 38h14" stroke="#5ad1ff" stroke-width="4"/><path d="M30 48l6 6 12-14" stroke="#e9eef3" stroke-width="4" fill="none"/>'),
        ("warm", "SYARIKAT AI", "bawa pelaburan berbilion", "syarikat", 1,
         '<rect x="4" y="12" width="52" height="36" rx="6" fill="none" stroke="#ff9a3c" stroke-width="4"/><text x="30" y="38" text-anchor="middle" font-family="JetBrains Mono" font-weight="800" font-size="20" fill="#ff9a3c">RM</text>'),
        ("hot", "KAU", "bayar bil setiap bulan", "atau", 0,
         '<path d="M10 4h40v52l-7-5-6 5-7-5-6 5-7-5-7 5z" fill="none" stroke="#ff3b30" stroke-width="4"/><path d="M18 18h24M18 28h24M18 38h12" stroke="#ff3b30" stroke-width="4"/>')]
rows_html, rows_js = [], []
for i, (c, name, why, wd, n, icon) in enumerate(ROWS):
    rows_html.append(f'<div class="row" id="r{i}" style="top:{560 + i * 160}px;border-color:{COL[c]}"><svg viewBox="0 0 60 60" class="ic">{icon}</svg>'
                     f'<div><div class="nm" style="color:{COL[c]}">{name}</div><div class="why">{why}</div></div><div class="vs mono" style="color:{COL[c]}">?</div></div>')
    rows_js.append(f'pop("#r{i}",{lt("beralah", wd, n) - 0.15},{{x:{-70 if i % 2 == 0 else 70},y:0}});')
S["beralah"] = dict(css=r"""
#root .row { position:absolute; left:80px; right:80px; height:136px; display:flex; align-items:center; gap:28px; padding:0 30px; border-radius:16px;
  border:3px solid; background:rgba(16,21,30,.94); }
#root .row .ic { flex:none; width:76px; height:76px; } #root .row .nm { font:900 54px "Inter",sans-serif; letter-spacing:-1px; line-height:1; }
#root .row .why { font:500 30px "JetBrains Mono",monospace; color:#aab4c0; margin-top:8px; } #root .row .vs { margin-left:auto; font-size:64px; font-weight:800; }
""", html=f"""
<div class="hud"><span class="l">KALAU TAK CUKUP…</span><span class="r hot">▲ SIAPA BERALAH?</span></div>
<div class="title" id="t6" style="top:250px">SIAPA PATUT<br><span class="hot">BERALAH?</span></div>
{chr(10).join(rows_html)}
""", js=JS0 + f"""
pop("#t6",{lt("beralah","siapa")-0.2});
{chr(10).join(rows_js)}
""")

# ---------------------------------------------------------------- 7 KOMEN: three buttons, one word
BTN = [("ice", "JEPUN", "jepun", 3), ("warm", "AI", "=ai", 3), ("hot", "RAKYAT", "rakyat", 0)]
btn_html = "".join(f'<div class="btn" id="b{i}" style="left:{80 + i * 316}px;border-color:{COL[c]};color:{COL[c]}">{n}</div>' for i, (c, n, _, _) in enumerate(BTN))
btn_js = "\n".join(f'tl.from("#b{i}",{{opacity:0,scale:.6,duration:.3,ease:"back.out(2)"}},{lt("komen", w, k) - 0.15});'
                   f'tl.to("#b{i}",{{backgroundColor:"{COL[c]}",color:"#07090c",duration:.12}},{lt("komen", w, k)});'
                   f'tl.to("#b{i}",{{backgroundColor:"rgba(16,21,30,.94)",color:"{COL[c]}",duration:.08}},{lt("komen", w, k) + 0.6});'
                   for i, (c, n, w, k) in enumerate(BTN))
S["komen"] = dict(css=r"""
#root .btn { position:absolute; top:620px; width:288px; height:200px; border:4px solid; border-radius:20px; background:rgba(16,21,30,.94);
  display:flex; align-items:center; justify-content:center; font:900 60px "Inter",sans-serif; letter-spacing:-1px; }
#root .down { position:absolute; left:0; right:0; top:880px; text-align:center; font:800 64px "JetBrains Mono",monospace; color:#e9eef3; }
""", html=f"""
<div class="hud"><span class="l">KOMEN</span><span class="r warm">● 1 PERKATAAN</span></div>
<div class="title" id="t7" style="top:250px">TULIS SATU<br><span class="warm">PERKATAAN</span></div>
{btn_html}
<div class="down" id="dn">⬇ KOMEN ⬇</div>
""", js=JS0 + f"""
pop("#t7",0.15);
{btn_js}
pop("#dn",{lt("komen","komen")-0.1});
tl.to("#dn",{{y:18,duration:.35,yoyo:true,repeat:11,ease:"sine.inOut"}},{lt("komen","komen")+0.4});
tl.to(".btn",{{scale:1.06,duration:.3,yoyo:true,repeat:5,ease:"sine.inOut",stagger:.1}},{lt("komen","rakyat")+0.6});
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

# ---------------------------------------------------------------- INDEX (texture, glows, gas meter, glitch, audio)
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
MET = dict(  # segment fills: (segment, start, duration)
    jepun=(T("kontrak") - 0.1, 0.9), ai=(T("johor") - 0.1, 4.6), rumah=(T("malam") - 0.6, 0.9))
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
#meter {{ position:absolute; left:80px; right:80px; top:1086px; z-index:14; }}
#meter .top {{ display:flex; justify-content:space-between; font:500 28px "JetBrains Mono",monospace; letter-spacing:3px; color:#6b7785; margin-bottom:10px; }}
#meter .bar {{ position:relative; height:34px; border-radius:8px; background:#11161d; border:2px solid #2a3440; overflow:hidden; display:flex; }}
#meter .seg {{ position:relative; height:100%; border-right:2px solid #07090c; }}
#meter .seg i {{ position:absolute; inset:0; transform-origin:0 50%; display:block; }}
#meter .seg b {{ position:absolute; left:10px; top:2px; font:800 24px "JetBrains Mono",monospace; color:#07090c; letter-spacing:2px; opacity:0; }}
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
  <div id="meter" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="6" data-track-kind="graphics">
    <div class="top"><span>BEKALAN GAS</span><span id="mst" style="color:#5ad1ff">● 0% DIGUNA</span></div>
    <div class="bar" id="mbar">
      <div class="seg" style="width:30%"><i id="mj" style="background:#5ad1ff"></i><b id="mjb">JEPUN</b></div>
      <div class="seg" style="width:42%"><i id="ma" style="background:#ff9a3c"></i><b id="mab">AI</b></div>
      <div class="seg" style="width:28%;border-right:0"><i id="mr" style="background:#ff3b30"></i><b id="mrb">RUMAH</b></div>
    </div>
  </div>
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
tl.set("#mj,#ma,#mr",{{scaleX:0}},0);
{chr(10).join(glow_js)}
{json.dumps(CUTS)}.forEach(t => {{
  tl.to("#glitch",{{opacity:1,duration:.03}},t-0.05);
  tl.to("#glitch",{{x:18,duration:.03}},t-0.02);
  tl.set("#glitch",{{x:0}},t+0.12);
  tl.to("#glitch",{{opacity:0,duration:.05}},t+0.07);
}});
const st = (t, txt, col) => {{ tl.set("#mst", {{textContent: txt, color: col}}, t); }};
// hook: meter shivers while the three ? pull on it
tl.to("#mbar",{{x:5,duration:.05,yoyo:true,repeat:11,ease:"none"}},{T("rebutan"):.2f});
tl.to("#mj",{{scaleX:1,duration:{MET['jepun'][1]},ease:"power2.out"}},{MET['jepun'][0]:.2f}); tl.to("#mjb",{{opacity:1,duration:.2}},{MET['jepun'][0] + 0.4:.2f}); st({MET['jepun'][0] + 0.4:.2f},"● 30% DIGUNA","#5ad1ff");
tl.to("#ma",{{scaleX:1,duration:{MET['ai'][1]},ease:"power1.in"}},{MET['ai'][0]:.2f}); tl.to("#mab",{{opacity:1,duration:.2}},{MET['ai'][0] + 1:.2f}); st({MET['ai'][0] + 1:.2f},"▲ 72% DIGUNA","#ff9a3c");
tl.to("#mr",{{scaleX:1,duration:{MET['rumah'][1]},ease:"power2.out"}},{MET['rumah'][0]:.2f}); tl.to("#mrb",{{opacity:1,duration:.2}},{MET['rumah'][0] + 0.4:.2f}); st({MET['rumah'][0] + 0.5:.2f},"▲ 100% PENUH","#ff3b30");
// terhad: the full bar flashes red and shakes
tl.to("#mbar",{{borderColor:"#ff3b30",boxShadow:"0 0 30px rgba(255,59,48,.6)",duration:.2,yoyo:true,repeat:5}},{T("terhad"):.2f});
tl.to("#mbar",{{x:8,duration:.04,yoyo:true,repeat:9,ease:"none"}},{T("terhad"):.2f}); st({T("terhad"):.2f},"▲ TERHAD","#ff3b30");
// beralah: each segment lights as its claimant is named
{json.dumps([["#mj", T("jepun", 2)], ["#ma", T("syarikat", 1)], ["#mr", T("atau")]])}.forEach(([s,t]) => {{
  tl.to(s,{{filter:"brightness(1.8)",duration:.15}},t); tl.to(s,{{filter:"brightness(1)",duration:.4}},t+0.8); }});
st({T("kalau"):.2f},"▲ TAK CUKUP?","#ff3b30");
// komen: the same three light up with the buttons
{json.dumps([["#mj", T("jepun", 3)], ["#ma", T("=ai", 3)], ["#mr", T("rakyat")]])}.forEach(([s,t]) => {{
  tl.to(s,{{filter:"brightness(1.8)",duration:.12}},t); tl.to(s,{{filter:"brightness(1)",duration:.4}},t+0.6); }});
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
