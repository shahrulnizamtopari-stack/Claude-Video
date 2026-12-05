"""Build the "Atas Kertas" film: index.html (footage + audio), compositions/gfx.html (paper graphics),
compositions/captions.html (word captions) and captions-layer.html (transparent captions-only root).

  python3 tools/build.py            -> preview/final with captions
  python3 tools/build.py --clean    -> index.html with the captions host hidden (clean plate render)

Graphics are authored on a 405x720 stage (the storyboard's frame size) scaled x8/3 to 1080x1920.
Word times come from tools/transcript.json (faster-whisper on assets/audio/voice.wav).
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAN = "--clean" in sys.argv
DUR = 69.5
K = 8 / 3  # stage -> 1080 scale

# ---------------------------------------------------------------- words
raw = json.load(open(os.path.join(ROOT, "tools/transcript.json")))["voice.wav"]
W = []
for w in raw:
    t = w["text"]
    if W and (t.startswith(",") or t.startswith("-")):  # RM10 ,000 / Hari -hari
        W[-1]["text"] += t
        W[-1]["end"] = w["end"]
        continue
    W.append(dict(w))
FIX = {"termenuh.": "termenung.", "empat": "4", "ya?": "ya.”", "tunggu": "“Tunggu", "ini,": "ni,",
       "tambak": "Tambak", "johor": "Johor"}
for w in W:
    w["text"] = FIX.get(w["text"], w["text"])

# ---------------------------------------------------------------- scenes (start times = first word)
S = [0.0, 3.6, 9.9, 14.82, 20.26, 27.04, 32.12, 37.9, 41.9, 49.06, 52.4, 55.78, 63.82, DUR]
TITLES = ["HOOK", "KENAPA BALIK?", "ATAS KERTAS", "DUIT BOLEH BUAT APA", "HARGA", "4 PAGI, TAMBAK", "ANAK DAH TIDUR",
          "PENUH vs KOSONG", "REALITI MALAYSIA", "HUJUNG BULAN", "BULAN DEPAN YA", "MANA LAGI KEJAM?", "KORANG PILIH MANA?"]

# ---------------------------------------------------------------- footage EDL: (id, src, start, end, media_start, grade, extra-style, zoom)
COOL = {"adjust": {"contrast": 0.14, "highlights": -0.25, "shadows": -0.1, "blacks": -0.12, "saturation": -0.3, "temperature": -0.12, "exposure": -0.15}, "details": {"vignette": 0.55}}
NIGHT = {"adjust": {"contrast": 0.12, "highlights": -0.2, "shadows": -0.12, "blacks": -0.1, "saturation": -0.35, "temperature": -0.18, "exposure": -0.3}, "details": {"vignette": 0.6}}
WARM = {"adjust": {"contrast": 0.1, "highlights": -0.2, "shadows": -0.05, "saturation": -0.15, "temperature": 0.14, "exposure": -0.1}, "details": {"vignette": 0.45}}
DIM = {"adjust": {"contrast": 0.14, "highlights": -0.25, "shadows": -0.12, "blacks": -0.12, "saturation": -0.35, "exposure": -0.2}, "details": {"vignette": 0.55}}
EDL = [
    ("v-rain", "rain-highway-night", S[4], S[5], 0.5, COOL, "object-position:50% 50%", (1.04, 1.12)),
    ("v-alarm", "alarm-4am", S[5], 28.62, 1.6, DIM, "object-position:62% 50%", (1.1, 1.16)),
    ("v-car", "car-night-traffic", 28.62, S[6], 3.0, COOL, "object-position:50% 50%", (1.02, 1.1)),
    ("v-light", "lights-off-night", S[6], 33.62, 2.0, NIGHT, "object-position:45% 50%", (1.05, 1.1)),
    ("v-child", "child-asleep", 33.62, S[7], 4.0, NIGHT, "object-position:62% 50%", (1.02, 1.1)),
    ("v-worker", "worker-late-night", S[7], S[8], 7.0, DIM, "object-position:46% 50%", (1.03, 1.1)),
    ("v-kl", "kl-night", S[8], 44.26, 0.2, WARM, "object-position:50% 50%", (1.05, 1.12)),
    ("v-family", "asian-family-tv", 44.26, S[9], 6.0, WARM, "object-position:42% 50%", (1.02, 1.08)),
    ("v-wallet", "empty-wallet", S[9], S[10], 5.0, DIM, "object-position:50% 0%;transform-origin:50% 0%", (1.42, 1.48)),
    ("v-boy", "boy-with-toy", S[10], S[11], 5.0, WARM, "object-position:45% 60%", (1.04, 1.1)),
    ("v-splitL", "car-night-traffic", S[11], S[12], 9.0, COOL, "width:540px;object-position:50% 50%", None),
    ("v-splitR", "man-head-down", S[11], S[12], 4.0, WARM, "left:540px;width:540px;object-position:66% 50%", None),
]

# ---------------------------------------------------------------- graphics, per scene, on the 405x720 stage
# each item: (id, html, anims) ; anims are JS lines using helpers in the gfx timeline
def slip(id_, x, y, r, amt, where, w=250, big=46):
    return f'''<div id="{id_}" class="cut el" data-r="{r}" style="left:{x}px;top:{y}px;width:{w}px;padding:16px 18px 18px">
  <div class="type sl">SLIP GAJI · {where}</div>
  <div class="type sr"><span>Gaji pokok</span><span>....</span></div><div class="type sr"><span>Elaun</span><span>....</span></div>
  <div class="type sj">JUMLAH / BULAN</div>
  <div class="serif" style="font-size:{big}px;margin-top:2px"><span class="hl" id="{id_}-amt">{amt}</span></div></div>'''

def ring(id_, x, y, w, h, rot=-4, c="#ff2d46"):
    return f'<svg id="{id_}" class="el" data-r="{rot}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" viewBox="0 0 100 60" preserveAspectRatio="none"><path class="draw" d="M14,36 C8,15 40,4 63,6 C87,8 99,23 94,39 C89,55 57,59 35,55 C14,51 3,40 13,25 C20,15 35,10 50,9" fill="none" stroke="{c}" stroke-width="3.4" stroke-linecap="round" vector-effect="non-scaling-stroke" pathLength="1"/></svg>'

def sticker(id_, x, y, r, big, small):
    return f'<div id="{id_}" class="cut el stk" data-r="{r}" style="left:{x}px;top:{y}px"><div class="type sb">{big}</div><div class="type ss">{small}</div></div>'

def torn(id_, top, h, flip, inner=""):
    poly = ("0 0,100% 0,100% 100%,92% 86%,85% 98%,74% 80%,63% 95%,52% 78%,41% 96%,30% 81%,19% 97%,9% 83%,0 95%" if flip
            else "0 6%,9% 0,19% 12%,30% 2%,41% 14%,52% 1%,63% 15%,74% 3%,85% 12%,92% 2%,100% 9%,100% 100%,0 100%")
    return f'<div id="{id_}" class="el torn" style="left:0;top:{top}px;width:405px;height:{h}px;clip-path:polygon({poly})">{inner}</div>'

G = {}  # scene index -> list of html, anims
def sc(i, items, anims):
    G[i] = (items, anims)

# 1 HOOK
sc(0, [
    '<div id="s1-note" class="cut el half" data-r="9" style="left:190px;top:120px;width:170px;height:96px"><div class="type" style="position:absolute;left:44px;top:30px;font-size:22px;font-weight:700;color:#f3eee2">S$ 3,000</div></div>',
    slip("s1-slip", 62, 200, -4, "RM10,000", "SINGAPURA", 280, 54),
    '<div id="s1-stamp" class="stamp el" data-r="-12" style="left:196px;top:392px">SINGAPURA</div>',
    '<div id="s1-title" class="serif el" style="left:34px;top:62px;font-size:44px;color:#fff">Gaji<br>sebulan.</div>',
], [
    "pop('#s1-title',0.05)", "pop('#s1-note',0.2,{y:-30})", "slam('#s1-slip',0.35)", "hl('#s1-slip-amt',0.6)", "stamp('#s1-stamp',2.4)",
])
# 2 WHY
sc(1, [
    slip("s2-slip1", 26, 70, -6, "RM10,000", "SINGAPURA", 220, 40),
    '<div id="s2-stamp" class="stamp el" data-r="-10" style="left:120px;top:236px;font-size:16px">BERHENTI</div>',
    slip("s2-slip2", 150, 330, 5, "RM3,500", "MALAYSIA", 225, 44),
    '<svg id="s2-arrow" class="el" style="left:40px;top:230px;width:140px;height:200px" viewBox="0 0 140 200"><path class="draw" pathLength="1" d="M60,30 C20,80 30,150 105,175 M88,160 L106,176 L84,184" fill="none" stroke="#ff2d46" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    '<div id="s2-why" class="mk el" data-r="-8" style="left:26px;top:500px;font-size:34px">kenapa?!</div>',
], [
    "slide('#s2-slip1',3.6,{y:-80})", "stamp('#s2-stamp',5.16)", "slide('#s2-slip2',7.3,{y:260})", "draw('#s2-arrow',7.6,0.6)",
    "hl('#s2-slip2-amt',7.95)", "pop('#s2-why',8.85)",
])
# 3 ON PAPER
sc(2, [
    '<div id="s3-note" class="cut el" data-r="-2" style="left:40px;top:70px;width:325px;height:250px;padding:26px"><div class="type sl" style="border:0">NOTA · 01</div><div class="serif" style="font-size:52px;margin-top:14px">Atas <span class="hl" id="s3-k">kertas</span>…</div><div class="serif" id="s3-sub" style="font-size:24px;margin-top:14px;color:#5b5346">memang nampak syurga.</div></div>',
    '<div id="s3-tape" class="tape el" data-r="-3" style="left:170px;top:58px"></div>',
    '<div id="s3-rate" class="cut el" data-r="3" style="left:62px;top:356px;width:280px;padding:14px 18px;background:#15171d;color:#f2ecdf;border:2px solid #ff2d46"><div class="type" style="font-size:11px;letter-spacing:2px;opacity:.7">KADAR TUKARAN</div><div class="type" style="font-size:30px;font-weight:700;margin-top:4px">S$1 ≈ RM3.3 <span style="color:#7fe08a">▲</span></div></div>',
    '<div id="s3-c1" class="el ck" style="left:62px;top:478px">Gaji besar <span class="mk">✓</span></div>',
    '<div id="s3-c2" class="el ck" style="left:212px;top:478px">Tukaran tinggi <span class="mk">✓</span></div>',
], [
    "slam('#s3-note',9.9)", "pop('#s3-tape',10.0)", "hl('#s3-k',10.12)", "pop('#s3-sub',10.94,{y:10})", "pop('#s3-c1',12.3)",
    "slide('#s3-rate',13.1,{x:300})", "pop('#s3-c2',13.75)",
])
# 4 MONEY
sc(3, [
    '<div id="s4-book" class="cut el" data-r="-3" style="left:36px;top:84px;width:300px;height:330px;background:repeating-linear-gradient(#fbf8f1 0 33px,#a9c3d8 33px 34px);padding:44px 18px 0 44px;border-left:2px solid #e39a9a"><div class="type" style="font-size:17px;line-height:34px;color:#16171c"><div>Deposit rumah <span class="mk" id="s4-t1">✓</span></div><div>Bagi mak ayah lebih <span class="mk" id="s4-t2">✓</span></div><div>Simpanan laju <span class="mk" id="s4-t3">✓</span></div></div></div>',
    '<svg id="s4-house" class="cut el" data-r="7" style="left:240px;top:330px;width:132px;height:112px;padding:8px" viewBox="0 0 116 96"><rect width="116" height="96" fill="#c9d6d4"/><path d="M18,92 V50 L58,20 L98,50 V92 Z" fill="#ff2d46"/><rect x="48" y="62" width="20" height="30" fill="#f4f3ef"/></svg>',
    '<div id="s4-tape" class="tape el" data-r="12" style="left:270px;top:320px"></div>',
    '<div id="s4-sv" class="el" style="left:44px;top:470px;width:220px"><div class="type" style="font-size:11px;letter-spacing:2px;color:#8a929b">SIMPANAN</div><div style="margin-top:6px;width:200px;height:16px;border:2px solid #fff"><div id="s4-bar" style="width:100%;height:100%;background:#ffcf4a;transform-origin:0 50%"></div></div></div>',
], [
    "slam('#s4-book',14.82)", "tick('#s4-t1',15.9)", "pop('#s4-house',16.2,{y:60})", "pop('#s4-tape',16.35)", "tick('#s4-t2',17.5)",
    "pop('#s4-sv',18.3)", "tick('#s4-t3',18.9)", "tl.fromTo('#s4-bar',{scaleX:0.08},{scaleX:0.9,duration:1.1,ease:'power2.out'},18.6)",
])
# 5 THE PRICE: paper tears open over footage
sc(4, [
    torn("s5-top", 0, 380, True, '<div class="serif" style="position:absolute;left:34px;top:190px;font-size:40px;color:#fff">Tapi…</div>'),
    torn("s5-bot", 340, 380, False),
    '<svg id="s5-str" class="el" style="left:0;top:0;width:405px;height:160px" viewBox="0 0 405 160"><path d="M284,0 C286,60 280,100 288,130" stroke="#c9d0d8" stroke-width="2" fill="none"/></svg>',
    '<div id="s5-tag" class="cut el" data-r="9" style="left:214px;top:120px;width:150px;height:180px;clip-path:polygon(50% 0,100% 18%,100% 100%,0 100%,0 18%);padding:52px 14px 0;text-align:center;background:#f0ead8"><div class="type" style="font-size:12px;letter-spacing:3px">HARGA</div><div class="mk" id="s5-q" style="font-size:42px;margin-top:6px">???</div><div class="type" id="s5-sub" style="font-size:10px;margin-top:12px;color:#5b5346">tak boleh dibayar<br>dengan duit</div></div>',
], [
    "tl.fromTo('#s5-top',{y:0},{y:-110,duration:0.55,ease:'power3.out'},20.4)", "tl.fromTo('#s5-bot',{y:0},{y:200,duration:0.55,ease:'power3.out'},20.4)",
    "tl.set('#s5-top .serif',{opacity:0},0)", "tl.to('#s5-top .serif',{opacity:1,duration:0.2},20.3)",
    "tl.fromTo('#s5-tag',{y:-420,rotation:-14},{y:0,rotation:9,duration:0.9,ease:'elastic.out(1,0.5)'},21.5)", "tl.fromTo('#s5-str',{y:-420},{y:0,duration:0.9,ease:'elastic.out(1,0.5)'},21.5)",
    "tl.set('#s5-q',{opacity:0},0)", "pop('#s5-q',24.5,{scale:2})", "tl.set('#s5-sub',{opacity:0},0)", "tl.to('#s5-sub',{opacity:1,duration:0.3},25.6)",
])
# 6 4AM CAUSEWAY
sc(5, [
    sticker("s6-clock", 26, 46, -5, "4:00", "PAGI"),
    '<svg id="s6-map" class="cut el" data-r="-4" style="left:30px;top:400px;width:170px;height:124px" viewBox="0 0 150 110"><rect width="150" height="110" fill="#b9cfd2"/><path d="M0,0 H150 V42 C110,50 60,40 0,52 Z" fill="#e7dfc8"/><path d="M0,78 C50,70 100,80 150,72 V110 H0 Z" fill="#d6cdb4"/><rect x="68" y="46" width="9" height="30" fill="#8b8270"/><rect class="car" x="70" y="50" width="4" height="4" fill="#ff2d46"/><rect class="car" x="70" y="56" width="4" height="4" fill="#ff2d46"/><rect class="car" x="70" y="62" width="4" height="4" fill="#ff2d46"/><rect class="car" x="70" y="68" width="4" height="4" fill="#ff2d46"/><text x="8" y="22" font-family="Special Elite" font-size="10" fill="#5b5346">JOHOR BAHRU</text><text x="70" y="100" font-family="Special Elite" font-size="10" fill="#5b5346">SINGAPURA</text></svg>',
    ring("s6-ring", 82, 430, 60, 70, -4),
    '<div id="s6-lbl" class="mk el" data-r="-6" style="left:206px;top:456px;font-size:20px;color:#fff">Tambak Johor</div>',
], [
    "slam('#s6-clock',27.28)", "slide('#s6-map',29.75,{x:-240})", "tl.from('#s6-map .car',{opacity:0,duration:0.1,stagger:0.12},30.1)",
    "draw('#s6-ring',30.3,0.5)", "pop('#s6-lbl',30.45)",
])
# 7 CHILD ASLEEP
days = "".join(f'<div class="day{" we" if i > 4 else ""}">{d}{"" if i > 4 else f"<svg id=s7-x{i} viewBox=\'0 0 40 60\' preserveAspectRatio=\'none\'><path class=draw pathLength=1 d=\'M4,6 L36,54 M36,8 L5,52\' stroke=\'#ff2d46\' stroke-width=\'5\' stroke-linecap=\'round\' fill=none /></svg>"}</div>'
               for i, d in enumerate(["ISN", "SEL", "RAB", "KHA", "JUM", "SAB", "AHD"]))
sc(6, [
    sticker("s7-clock", 232, 46, 5, "9:00", "MALAM"),
    f'<div id="s7-cal" class="cut el" data-r="-2" style="left:22px;top:430px;width:360px;padding:8px"><div class="cal">{days}</div></div>',
    ring("s7-ring", 268, 420, 112, 76, 3),
], [
    "slam('#s7-clock',32.5)", "slide('#s7-cal',35.1,{y:200})",
    *[f"draw('#s7-x{i}',{35.45 + i * 0.22:.2f},0.18)" for i in range(5)], "draw('#s7-ring',36.95,0.5)",
])
# 8 FULL vs EMPTY
gauges = "".join(f'''<div id="s8-g{i}" class="cut el" data-r="{[-3, 2, -1][i]}" style="left:{40 + i * 112}px;top:300px;width:92px;height:190px;padding:10px">
 <div class="type" style="font-size:12px;font-weight:700;letter-spacing:2px;text-align:center">{n}</div>
 <div style="position:absolute;left:24px;right:24px;bottom:34px;top:36px;border:2px solid #16171c"><div id="s8-f{i}" style="position:absolute;left:0;right:0;bottom:0;height:100%;background:{c};transform-origin:50% 100%"></div></div>
 <div class="type" id="s8-p{i}" style="position:absolute;bottom:10px;left:0;right:0;text-align:center;font-size:13px;font-weight:700;color:{c}">{p}%</div></div>'''
                  for i, (n, p, c) in enumerate([("BANK", 94, "#e0a800"), ("BADAN", 14, "#ff2d46"), ("JIWA", 8, "#ff2d46")]))
sc(7, [
    '<div id="s8-h" class="serif el" style="left:28px;top:60px;font-size:40px;color:#fff;text-shadow:0 2px 12px #000a">Penuh…<br>tapi <span class="hl pk" id="s8-k">kosong</span>.</div>',
    gauges,
], [
    "pop('#s8-h',38.0)", "tl.set('#s8-k',{opacity:0},0)", "pop('#s8-k',40.9,{scale:1.6})",
    "pop('#s8-g0',37.95,{y:80})", "pop('#s8-g1',38.05,{y:80})", "pop('#s8-g2',38.15,{y:80})",
    "tl.fromTo('#s8-f0',{scaleY:0.2},{scaleY:0.94,duration:0.8,ease:'power2.out'},38.2)",
    "tl.fromTo('#s8-f1',{scaleY:0.9},{scaleY:0.14,duration:1.4,ease:'power2.inOut'},39.55)",
    "tl.fromTo('#s8-f2',{scaleY:0.9},{scaleY:0.08,duration:1.4,ease:'power2.inOut'},40.2)",
])
# 9 MALAYSIA
sc(8, [
    '<div id="s9-chip" class="chip el" style="left:28px;top:60px">REALITI · MALAYSIA</div>',
    slip("s9-slip", 150, 330, 6, "RM3,500", "MALAYSIA", 210, 38),
    '<div id="s9-tape" class="tape el" data-r="-8" style="left:220px;top:320px"></div>',
], [
    "pop('#s9-chip',42.6)", "slam('#s9-slip',44.5)", "pop('#s9-tape',44.65)", "hl('#s9-slip-amt',44.8)",
])
# 10 END OF MONTH
rows = "".join(f'<div class="rr"><span>{a}</span><span>{b}</span></div>' for a, b in
               [("Gaji", "3,500"), ("Rumah", "-1,100"), ("Kereta", "-750"), ("Makan", "-900"), ("Bil", "-300"), ("Hutang lain", "-400")])
sc(9, [
    f'<div id="s10-rc" class="cut type el" data-r="-3" style="left:150px;top:40px;width:220px;padding:22px 18px 20px;font-size:13px;line-height:1.7;clip-path:polygon(0 0,100% 0,100% 97%,94% 100%,88% 97%,82% 100%,76% 97%,70% 100%,64% 97%,58% 100%,52% 97%,46% 100%,40% 97%,34% 100%,28% 97%,22% 100%,16% 97%,10% 100%,4% 97%,0 100%)"><div style="text-align:center;letter-spacing:3px;font-size:11px;color:#8a929b">HUJUNG BULAN</div><div class="dash"></div>{rows}<div class="dash"></div><div class="rr" id="s10-baki" style="font-weight:700;font-size:17px"><span>BAKI</span><span style="color:#ff2d46">RM50</span></div></div>',
    ring("s10-ring", 282, 224, 84, 46),
    '<div id="s10-note" class="mk el" data-r="-4" style="left:220px;top:290px;font-size:15px;color:#fff">*angka contoh</div>',
], [
    "tl.fromTo('#s10-rc',{y:-420},{y:0,duration:0.9,ease:'power2.out'},49.06)", "tl.from('#s10-rc .rr',{opacity:0,x:-8,duration:0.2,stagger:0.22},49.5)",
    "draw('#s10-ring',51.3,0.45)", "pop('#s10-note',51.6)",
])
# 11 TOY
sc(10, [
    '<div id="s11-note" class="el sticky" data-r="-3" style="left:44px;top:300px;width:300px;height:190px;padding:28px 24px"><div class="mk" style="font-size:30px;line-height:1.25;color:#16171c"><span class="nw">“Tunggu</span> <span class="nw">gaji</span> <span class="nw">bulan</span> <span class="nw">depan</span> <span class="nw">ya.”</span></div></div>',
], [
    "slam('#s11-note',54.15)", "tl.from('#s11-note .nw',{opacity:0,duration:0.12,stagger:0.24},54.3)",
])
# 12 WHICH IS CRUELER
sc(11, [
    '<div id="s12-div" class="el" style="left:192px;top:0;width:22px;height:720px;background:#ff2d46;clip-path:polygon(30% 0,80% 0,60% 8%,90% 18%,55% 30%,85% 42%,50% 55%,90% 66%,55% 78%,85% 90%,60% 100%,20% 100%,40% 90%,10% 78%,45% 66%,5% 55%,40% 42%,10% 30%,45% 18%,15% 8%)"></div>',
    '<div id="s12-t" class="cut el" data-r="-2" style="left:70px;top:60px;width:265px;padding:12px;text-align:center"><div class="serif" style="font-size:36px">Mana lagi <span class="hl">kejam?</span></div></div>',
    '<div id="s12-l" class="cut el" data-r="-4" style="left:16px;top:400px;width:160px;padding:10px;text-align:center"><div class="type" style="font-size:10px;letter-spacing:2px;color:#5d6269">SINGAPURA</div><div class="serif" style="font-size:28px">Penat badan</div></div>',
    '<div id="s12-r" class="cut el" data-r="4" style="left:226px;top:420px;width:160px;padding:10px;text-align:center"><div class="type" style="font-size:10px;letter-spacing:2px;color:#b07f00">MALAYSIA</div><div class="serif" style="font-size:28px">Penat otak</div></div>',
], [
    "tl.fromTo('#s12-div',{scaleY:0,transformOrigin:'50% 0%'},{scaleY:1,duration:0.4,ease:'power3.out'},55.78)",
    "slam('#s12-t',56.55)", "slam('#s12-l',57.5)", "slam('#s12-r',60.35)",
])
# 13 CTA
cards = "".join(f'''<div id="s13-c{i}" class="cut el" data-r="{-4 if i == 0 else 4}" style="left:{34 + i * 178}px;top:{220 + i * 24}px;width:160px;padding:14px">
 <div style="display:flex;align-items:center;gap:8px"><div style="width:24px;height:24px;border:2.5px solid #16171c"></div><span class="serif" style="font-size:30px">{k}</span></div>
 <div class="type" style="font-size:12px;letter-spacing:2px;color:#5d6269;margin-top:10px">{n}</div>
 <div class="serif" style="font-size:28px;margin-top:2px">{a}</div><div style="font:500 12px Inter;color:#5b5346;margin-top:4px">keluarga {d}</div></div>'''
                for i, (k, n, a, d) in enumerate([("A", "SINGAPURA", "RM10,000", "jauh"), ("B", "MALAYSIA", "RM3,500", "dekat")]))
sc(12, [
    '<div id="s13-h" class="serif el" style="left:34px;top:64px;font-size:44px;color:#fff">Korang<br>pilih <span class="hl">mana</span>?</div>',
    cards,
    '<div id="s13-b" class="cut el" data-r="-2" style="left:96px;top:420px;width:220px;padding:14px 18px;border-radius:18px;text-align:center"><div class="mk" style="font-size:24px;color:#16171c">Luah kat komen ↓</div></div>',
], [
    "pop('#s13-h',63.9)", "slam('#s13-c0',64.65)", "slam('#s13-c1',65.0)", "slam('#s13-b',66.75)",
    "tl.to('#s13-b',{y:-6,duration:0.35,ease:'sine.inOut',yoyo:true,repeat:3},67.4)",
])

PAPER = {0, 1, 2, 3, 12}  # scenes with the full dark paper background (no footage)

# ---------------------------------------------------------------- gfx composition
def gfx():
    hosts, js = [], []
    for i in range(13):
        a, b = S[i], S[i + 1]
        items, anims = G[i]
        bg = '<div class="bgd"></div>' if i in PAPER else ""
        hud = f'<div class="hud"><span>ISU GAJI · SG vs MY</span><b>▲ {TITLES[i]}</b></div>'
        hosts.append(f'''    <div id="sc{i + 1}" class="clip scene" data-start="{a:.2f}" data-duration="{b - a:.2f}" data-track-index="{1 + i % 2}">
      <div class="stage">{bg}
        {chr(10).join("        " + x for x in items)}
        {hud}
      </div>
    </div>''')
        js += [f"    {x};" for x in anims]
        if i + 1 < 13 and (i in PAPER) and (i + 1 in PAPER):  # quick push between paper scenes
            js.append(f"    tl.fromTo('#sc{i + 2} .stage',{{y:60,opacity:0.0}},{{y:0,opacity:1,duration:0.35,ease:'power3.out'}},{b:.2f});")
    return f'''<template>
  <style>
    @font-face{{font-family:"Marker";src:url(assets/fonts/PermanentMarker.woff2)}}
    @font-face{{font-family:"Courier Prime";src:url(assets/fonts/CourierPrime.woff2)}}
    @font-face{{font-family:"Special Elite";src:url(assets/fonts/SpecialElite.woff2)}}
    #root{{position:absolute;inset:0;pointer-events:none;font-family:Inter,sans-serif;color:#fff}}
    #root .scene{{position:absolute;inset:0;overflow:hidden}}
    #root .stage{{position:absolute;left:0;top:0;width:405px;height:720px;transform:scale({K:.6f});transform-origin:0 0}}
    #root .bgd{{position:absolute;inset:0;background:radial-gradient(ellipse 120% 70% at 50% 0%,#4f0d16 0,#1a080c 48%,#07080c 100%)}}
    #root .bgd::after{{content:"";position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,transparent 55%,rgba(0,0,0,.45) 100%)}}
    #root .el{{position:absolute}}
    #root .cut{{background:#f4f3ef;color:#16171c;box-shadow:0 14px 30px rgba(0,0,0,.6),0 2px 4px rgba(0,0,0,.4)}}
    #root .serif{{font-family:Inter;font-weight:900;line-height:.95;letter-spacing:-.5px;text-transform:uppercase}}
    #root .type{{font-family:"Courier Prime",monospace}}
    #root .mk{{font-family:"Marker";color:#ff2d46}}
    #root .hl{{color:#ff2d46;display:inline-block}}
    #root .hl.pk{{color:#ffcf4a}}
    #root .sl{{font-size:11px;letter-spacing:2px;color:#5d6269;border-bottom:1.5px dashed #9b927f;padding-bottom:6px}}
    #root .sr{{font-size:11px;display:flex;justify-content:space-between;color:#5b5346}}
    #root .sr:first-of-type{{margin-top:8px}}
    #root .sj{{font-size:10px;margin-top:10px;color:#5d6269}}
    #root .stamp{{font:700 20px "Special Elite";color:#ff2d46;border:3px solid #ff2d46;padding:4px 10px;border-radius:4px;letter-spacing:2px;background:rgba(10,10,14,.55)}}
    #root .tape{{width:78px;height:24px;background:rgba(255,207,74,.55);box-shadow:0 1px 2px #0002}}
    #root .half{{background:radial-gradient(circle,#2a2723 38%,transparent 41%) 0 0/5px 5px,#bdb6a8}}
    #root .ck{{font:700 16px Inter;color:#fff}} #root .ck .mk{{font-size:24px}}
    #root .stk{{width:140px;padding:10px 14px;background:#16171c;color:#fff;text-align:center;border:2px solid #ff2d46}}
    #root .stk .sb{{font-size:36px;font-weight:700}} #root .stk .ss{{font-size:11px;letter-spacing:3px;color:#ff2d46}}
    #root .torn{{background:radial-gradient(ellipse 120% 70% at 50% 0%,#4f0d16 0,#1a080c 60%,#0b0b10 100%);box-shadow:0 6px 12px #0006}}
    #root .cal{{display:grid;grid-template-columns:repeat(7,1fr);gap:3px}}
    #root .day{{height:46px;border:1.5px solid #9b927f;position:relative;font:700 10px "Courier Prime";padding:2px}}
    #root .day.we{{background:#fff6c9}}
    #root .day svg{{position:absolute;left:3px;right:3px;top:12px;bottom:3px;width:calc(100% - 6px);height:calc(100% - 15px)}}
    #root .rr{{display:flex;justify-content:space-between}}
    #root .dash{{border-top:1.5px dashed #9b927f;margin:6px 0}}
    #root .sticky{{background:#ffe36b;box-shadow:0 12px 20px rgba(0,0,0,.45)}}
    #root .chip{{font:800 11px Inter;color:#fff;background:#ff2d46;padding:5px 9px;border-radius:5px;letter-spacing:.5px}}
    #root .hud{{position:absolute;left:20px;right:20px;top:16px;display:flex;justify-content:space-between;font:700 11px "JetBrains Mono";letter-spacing:1.5px;color:#e4e8ec;text-shadow:0 1px 4px #000}}
    #root .hud b{{color:#ff2d46}}
    #root svg{{overflow:visible}}
  </style>
  <div id="root" data-composition-id="gfx" data-width="1080" data-height="1920" data-layout-allow-overflow data-layout-allow-overlap>
{chr(10).join(hosts)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    document.querySelectorAll('#root [data-r]').forEach(e => gsap.set(e, {{ rotation: +e.dataset.r }}));
    document.querySelectorAll('#root .draw').forEach(p => gsap.set(p, {{ strokeDasharray: 1, strokeDashoffset: 1 }}));
    const R = s => +(document.querySelector(s)?.dataset.r || 0);
    const pop = (s, t, v = {{}}) => tl.from(s, {{ opacity: 0, scale: v.scale || 0.6, x: v.x || 0, y: v.y || 0, duration: 0.42, ease: 'back.out(2)' }}, t);
    const slam = (s, t) => tl.from(s, {{ opacity: 0, scale: 1.35, rotation: R(s) - 6, duration: 0.32, ease: 'power3.in' }}, t);
    const slide = (s, t, v) => tl.from(s, {{ x: v.x || 0, y: v.y || 0, opacity: 0, duration: 0.5, ease: 'power3.out' }}, t);
    const stamp = (s, t) => tl.from(s, {{ opacity: 0, scale: 2.4, duration: 0.22, ease: 'power4.in' }}, t);
    const hl = (s, t) => tl.fromTo(s, {{ scale: 1 }}, {{ scale: 1.12, duration: 0.14, yoyo: true, repeat: 1, ease: 'power2.out' }}, t);
    const tick = (s, t) => tl.from(s, {{ opacity: 0, scale: 2.2, duration: 0.25, ease: 'back.out(3)' }}, t);
    const draw = (s, t, d) => tl.to(s + ' .draw', {{ strokeDashoffset: 0, duration: d, ease: 'power2.inOut' }}, t);
{chr(10).join(js)}
    window.__timelines["gfx"] = tl;
  </script>
</template>
'''

# ---------------------------------------------------------------- captions
KEY = {"RM10,000", "RM3,500", "syurga.", "harga", "4", "pagi", "9", "malam,", "kosong.", "penuh", "termenung.", "kejam?",
       "badan", "otak", "komen.", "deposit", "rumah,", "kertas,", "Tambak", "Johor", "dekat"}
def phrases():
    out, cur = [], []
    for w in W:
        cur.append(w)
        end = w["text"][-1] in ".,?!”" or len(cur) >= 5
        if end and (len(cur) >= 2 or w["text"][-1] in ".?!”"):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def captions():
    groups, js = [], []
    ph = phrases()
    for gi, p in enumerate(ph):
        a = p[0]["start"]
        nxt = ph[gi + 1][0]["start"] if gi + 1 < len(ph) else DUR - 0.3
        b = min(nxt, p[-1]["end"] + 0.6)
        if b - a < 0.4: b = a + 0.4
        spans = []
        for wi, w in enumerate(p):
            t = w["text"]; k = t in KEY
            spans.append(f'<span class="w{" k" if k else ""}" id="c{gi}w{wi}">{html.escape(t)}</span>')
            js.append(f'    tl.from("#c{gi}w{wi}", {{ opacity: 0, y: 14, scale: 0.86, duration: 0.18, ease: "back.out(2)" }}, {max(a, w["start"] - 0.04):.2f});')
        groups.append(f'    <div id="c{gi}" class="clip cap" data-start="{a:.2f}" data-duration="{b - a:.2f}" data-track-index="1"><div class="in">{" ".join(spans)}</div></div>')
    return f'''<template>
  <style>
    #root{{position:absolute;inset:0;pointer-events:none}}
    #root .cap{{position:absolute;left:90px;right:90px;top:1430px;text-align:center}}
    #root .in{{display:inline;font:800 50px/1.42 Inter,sans-serif;color:#fff;background:rgba(5,6,10,.62);padding:4px 18px;border-radius:12px;
      box-decoration-break:clone;-webkit-box-decoration-break:clone;text-shadow:0 3px 0 rgba(0,0,0,.55)}}
    #root .w{{display:inline-block}}
    #root .w.k{{color:#ff2d46;font-weight:900}}
  </style>
  <div id="root" data-composition-id="caps" data-width="1080" data-height="1920" data-layout-allow-overflow>
{chr(10).join(groups)}
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
    window.__timelines["caps"] = tl;
  </script>
</template>
'''

# ---------------------------------------------------------------- root
def grade(g):
    return html.escape(json.dumps(g, separators=(",", ":")), quote=True)

SFX = []  # (id, file, t, vol)
for t in [0.35, 3.6, 7.3, 9.9, 14.82, 27.28, 32.5, 44.5, 54.15, 56.55, 57.5, 60.35, 64.65, 65.0, 66.75]:
    SFX.append(("click-soft.mp3", t, 0.5))
for t in [2.4, 5.16]:
    SFX.append(("click.mp3", t, 0.55))
for t in [20.3, 35.1, 49.06, 55.78, 63.82]:
    SFX.append(("whoosh-short.mp3", t, 0.35))
for t in [15.9, 17.5, 18.9, 35.45, 35.67, 35.89, 36.11, 36.33, 51.3]:
    SFX.append(("click.mp3", t, 0.25))
SFX.append(("ping.mp3", 24.5, 0.2))
LEN = {"click-soft.mp3": 0.366, "click.mp3": 0.366, "whoosh-short.mp3": 0.575, "ping.mp3": 1.0}

def root(caps_only=False):
    vids, tlj = [], []
    if not caps_only:
        for n, (vid, src, a, b, ms, g, st, z) in enumerate(EDL):
            vids.append(f'      <video id="{vid}" class="clip shot" src="assets/broll/{src}.mp4" muted playsinline data-color-grading="{grade(g)}" data-start="{a:.2f}" data-duration="{b - a:.2f}" data-media-start="{ms}" data-track-index="{1 + n % 2}" style="z-index:{2 + n};{st}"></video>')
            if z:
                tlj.append(f'      tl.fromTo("#{vid}", {{ scale: {z[0]} }}, {{ scale: {z[1]}, duration: {b - a:.2f}, ease: "none" }}, {a:.2f});')
        vids.append(f'      <audio id="voice" class="clip" src="assets/audio/voice.wav" data-start="0" data-duration="67.8" data-track-index="10" data-volume="1"></audio>')
        vids.append(f'      <audio id="pad" class="clip" src="assets/audio/pad.wav" data-start="0" data-duration="{DUR}" data-track-index="11" data-volume="0.55"></audio>')
        for k, (f, t, v) in enumerate(SFX):
            vids.append(f'      <audio id="sx{k}" class="clip" src="assets/audio/{f}" data-start="{t:.2f}" data-duration="{LEN[f]}" data-track-index="{12 + k % 3}" data-volume="{v}"></audio>')
        vids.append(f'''      <div id="gfx" data-composition-id="gfx" data-composition-src="compositions/gfx.html" data-start="0" data-duration="{DUR}"
        data-track-index="20" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:50"></div>''')
    caps_style = "z-index:60;display:var(--caps, block)"
    vids.append(f'''      <div id="caps" data-composition-id="caps" data-composition-src="compositions/captions.html" data-start="0" data-duration="{DUR}"
        data-track-index="21" data-track-kind="captions" data-width="1080" data-height="1920" style="{caps_style}"></div>''')
    bg = "transparent" if caps_only else "#07080c"
    rootstyle = ' style="--caps:none"' if (CLEAN and not caps_only) else ""
    return f'''<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {bg}; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: {bg}; }}
      .shot {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <!-- "Atas Kertas" (gaji Singapura vs Malaysia). Generated by tools/build.py: edit the plan there. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920"{rootstyle}>
{chr(10).join(vids)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tlj)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''

# captions time is relative to the caps host (which starts at 0.15 = voice offset): word times are voice-file times. OK.
os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
open(os.path.join(ROOT, "compositions/gfx.html"), "w").write(gfx())
open(os.path.join(ROOT, "compositions/captions.html"), "w").write(captions())
open(os.path.join(ROOT, "index.html"), "w").write(root())
cl = os.path.join(ROOT, "captions-layer.html")
if "--caps-layer" in sys.argv:
    open(cl, "w").write(root(caps_only=True))
elif os.path.exists(cl):
    os.remove(cl)
print("built", "clean" if CLEAN else "full", f"{len(phrases())} caption groups")
