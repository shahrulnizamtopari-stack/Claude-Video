#!/usr/bin/env python3
"""Kemelut MB Selangor. Style Label Merah, timed to assets/transcript.json. Facts: research/kemelut-mb-selangor.md"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lm import *
BLUE = "#6E8FD8"
f = Film("KEMELUT MB SELANGOR", 56.2, "DIS 2026", transcript="assets/transcript.json", vo_len=54.16)
w = f.word

# ---- own objects -----------------------------------------------------------
GEO = json.load(open(os.path.join(ROOT, "..", "bersatu-video", "assets", "geo", "my-states.json")))
def geo():
    k = 300; lon0, lat1 = 99.5, 6.9; P = lambda p: f"{(p[0]-lon0)*k:.1f} {(lat1-p[1])*k:.1f}"; out = {}
    for g in GEO["features"]:
        b = g["bbox"]
        if b[0] > 105: continue
        polys = g["geometry"]["coordinates"]; polys = [polys] if g["geometry"]["type"] == "Polygon" else polys
        out[g["properties"]["name"]] = "".join("M" + "L".join(P(p) for p in r) + "Z" for q in polys for r in q)
    return out
G = geo(); assert "Selangor" in G and "Putrajaya" in G, list(G)
def peta(s, t_red, views, label=None, y=430, h=960, putra=False):
    """views = [(t, dur, cx, cy, width)] camera over the flat map, in map units"""
    i = s.nid("map"); ar = h / 1080
    st = "".join(f'<path d="{d}" fill="#2A2E2E" stroke="#5A6060" stroke-width="2.5"/>' for n, d in G.items() if n != "Selangor")
    dot = '<circle cx="660" cy="1190" r="0"/>'
    px, py = (101.69 - 99.5) * 300, (6.9 - 2.93) * 300
    dot = f'<circle id="{i}pr" cx="{px}" cy="{py}" r="9" fill="none" stroke="{WHITE}" stroke-width="2.5"/><circle cx="{px}" cy="{py}" r="6.5" fill="{WHITE}"/>' if putra else ""
    s.add(f'<svg class="a" id="{i}" data-layout-ignore style="left:0;top:{y}px;-webkit-mask-image:linear-gradient(transparent,#000 9%,#000 82%,transparent)" width="1080" height="{h}" viewBox="0 0 1080 {h}">{st}<path d="{G["Selangor"]}" fill="#3A4040" stroke="{WHITE}" stroke-width="2.5"/><path id="{i}s" d="{G["Selangor"]}" fill="{RED}" stroke="{WHITE}" stroke-width="3"/>{dot}</svg>')
    s.fade(i, 0.02, 4 * F); s.tw(f"#{i}s", dict(opacity=0), dict(opacity=1), t_red, 5 * F)
    if putra: s.tw(f"#{i}pr", dict(attr=dict(r=9), opacity=1), dict(attr=dict(r=30), opacity=0), .1, .9, "power2.out")
    v0 = views[0]; s.js.append(f'{{const e=document.querySelector("#{i}"),o={{x:{v0[2]},y:{v0[3]},w:{v0[4]}}},p=()=>e.setAttribute("viewBox",`${{o.x-o.w/2}} ${{o.y-o.w*{ar:.4f}/2}} ${{o.w}} ${{o.w*{ar:.4f}}}`);p();' +
        "".join(f'tl.fromTo(o,{{x:{a[2]},y:{a[3]},w:{a[4]}}},{{x:{b[2]},y:{b[3]},w:{b[4]},duration:{b[1]},ease:"power3.inOut",immediateRender:false,onUpdate:p}},{round(b[0],3)});' for a, b in zip(views, views[1:])) + "}")
SEL = (101.35 - 99.5) * 300, (6.9 - 3.2) * 300
def undi(s, t, drops, y=760):
    """ballot box; one paper falls in at every time in drops"""
    i = s.nid("bx")
    for k, dt in enumerate(drops):
        p = s.nid("pp"); s.add(f'<svg class="a" id="{p}" data-layout-ignore style="left:410px;top:{y-250}px" width="260" height="320" viewBox="0 0 260 320"><rect width="260" height="320" rx="8" fill="#F4F2EC"/><g stroke="#8c8a84" stroke-width="12"><path d="M30 60H160M30 130H160M30 200H160"/></g><g fill="none" stroke="#15181A" stroke-width="6"><rect x="190" y="40" width="42" height="42"/><rect x="190" y="110" width="42" height="42"/><rect x="190" y="180" width="42" height="42"/></g><path d="M196 {[46,116,186][k%3]}l30 30m0-30l-30 30" stroke="{RED}" stroke-width="9"/></svg>')
        s.js.append(f'tl.set("#{p}",{{rotation:{[-5,4,-2][k%3]},opacity:0}},0);tl.set("#{p}",{{opacity:1}},{dt:.3f});'); s.tw(f"#{p}", dict(y=100), dict(y=330), dt, .36, "power2.in"); s.cue("paper", dt + .3)
    s.add(f'<svg class="a" id="{i}" style="left:240px;top:{y}px" width="600" height="500" viewBox="0 0 600 500"><path d="M40 60H560L590 130H10Z" fill="#C9CDCB"/><rect x="170" y="84" width="260" height="20" rx="10" fill="#0F1111"/><rect x="10" y="130" width="580" height="360" rx="10" fill="{WHITE}"/><rect x="10" y="130" width="580" height="70" fill="{RED}"/><text x="300" y="370" text-anchor="middle" font-family="Anton" font-size="140" fill="#15181A">UNDI</text><rect x="255" y="402" width="90" height="12" fill="{RED}"/></svg>'); s.rise(i, t, 60, 8 * F)
def orang(s, t, step, y=880, n=7):
    for r in range(3):
        for k in range(n):
            i = s.nid("o"); x = 76 + k * 136 + (r % 2) * 0; hot = (r * n + k) % 3 == 1
            s.add(f'<svg class="a" id="{i}" style="left:{x}px;top:{y+r*165}px" width="112" height="150" viewBox="0 0 112 150"><circle cx="56" cy="36" r="30" fill="{RED if hot else WHITE}"/><path d="M4 150q0-76 52-76t52 76z" fill="{RED if hot else WHITE}"/></svg>'); s.rise(i, t + (r * n + k) * step, 30, 5 * F)

# ---- film ------------------------------------------------------------------
s = f.scene("hook", 0); s.plate("kota.jpg", 1.1)
s.crack(540, 1180, w("bergolak") + .05, r=560); s.head("PUTRAJAYA", 0.0, 76, 470, 196); s.box("BELUM HABIS", w("belum") - .05, 76, 720, 150); s.head("BERGOLAK", w("bergolak"), 76, 930, 196, mode="slam");

s = f.scene("giliran", w("Sekarang"), "push-left"); s.flat()
peta(s, s.at(w("Selangor")), [(0, 0, 640, 900, 1300), (s.at(w("Selangor")) - .45, .75, SEL[0], SEL[1], 600)], y=420, h=880, putra=True)
s.head("GILIRAN", s.at(w("giliran")), 76, 320, 130); s.box("SELANGOR PULA!", s.at(w("Selangor")), 76, 1265, 132, mode="slam")

s = f.scene("undi", w("Adakah"), "push-up"); s.flat()
s.head("RAKYAT SELANGOR", s.at(w("rakyat")), 0, 340, 124, align="c"); s.head("KELUAR MENGUNDI", s.at(w("keluar")), 0, 490, 124, align="c")
undi(s, .3, [s.at(w("mengundi")), s.at(w("sekali")), s.at(w("lagi"))], 860); s.box("SEKALI LAGI?", s.at(w("sekali")), 0, 1376, 104, align="c")

s = f.scene("anwar", w("Selepas") - .08, "push-left"); s.plate("parlimen.jpg")
s.tag("KENYATAAN PERDANA MENTERI"); s.head("ANWAR UMUM", s.at(w("mengumumkan")), 76, 420, 150)
s.cutout("anwar.png", .1, -3, 600, 1340, "ANWAR IBRAHIM", "", 76, 1290)

a = w("Amirudin") - .06
s = f.scene("amirudin", a, "push-up"); s.plate("parlimen.jpg")
s.kicker("FMT · 21 DIS 2026"); s.cards([dict(x=110, y=385, w=850, t=.08, img="fmt-amirudin.jpg", under=s.at(w("bakal", 2)), line=(505, 198, 250))])
s.head("MASUK KE", s.at(w("masuk")), 76, 1205, 84); s.box("JABATAN PERDANA MENTERI", s.at(w("kejabatan")), 76, 1320, 86)

s = f.scene("kerusi", w("kerusi") - .06, "cut"); s.flat()
s.add('''<div class="a" id="lampu" data-layout-ignore style="left:140px;top:330px;width:800px;height:1010px;background:linear-gradient(rgba(240,242,239,.26),rgba(240,242,239,.03));clip-path:polygon(42% 0,58% 0,100% 100%,0 100%)"></div>
<svg class="a" id="kerusi-svg" style="left:290px;top:620px" width="500" height="720" viewBox="0 0 500 720"><ellipse cx="250" cy="690" rx="240" ry="26" fill="#000" opacity=".6"/><path d="M95 360V60Q95 10 150 10H350Q405 10 405 60V360Z" fill="#2A2E2E" stroke="#C9CDCB" stroke-width="8"/><path d="M130 340V80Q130 45 165 45H335Q370 45 370 80V340Z" fill="#EF331F"/><g fill="#9e1d10"><circle cx="195" cy="120" r="9"/><circle cx="305" cy="120" r="9"/><circle cx="250" cy="185" r="9"/><circle cx="195" cy="250" r="9"/><circle cx="305" cy="250" r="9"/></g><rect x="60" y="350" width="380" height="80" rx="22" fill="#EF331F"/><path d="M40 260H95V440H40ZM405 260H460V440H405Z" fill="#2A2E2E" stroke="#C9CDCB" stroke-width="8"/><path d="M80 440L60 690M420 440L440 690M165 440V650M335 440V650" stroke="#C9CDCB" stroke-width="20" stroke-linecap="round"/></svg>''')
s.fade("lampu", .1); s.rise("kerusi-svg", .05, 60, 8 * F); s.head("KERUSI MENTERI BESAR", .06, 0, 350, 104, align="c"); s.cue("impact", .06, .7); s.pill("SELANGOR", s.at(w("Selangor", 3)), 0, 500, "r", "c", 40)
s.box("JADI PERHATIAN", s.at(w("menjadi")), 0, 1240, 116, align="c", hit=False)

s = f.scene("tiga", w("Tiga") - .08, "push-up"); s.plate("kota.jpg")
s.tag("MENURUT SUMBER FMT"); s.head("3", .08, 76, 380, 420, RED); s.head("NAMA", s.at(w("nama")), 330, 440, 170); s.box("DARIPADA PKR", s.at(w("daripada")), 330, 660, 104)
s.cards([dict(x=76, y=930, w=928, t=s.at(w("disebut")), img="fmt-3exco.jpg", under=s.at(w("pengganti")), line=(35, 285, 452))])

s = f.scene("nama", w("Najwan") - .08, "push-left"); s.flat()
s.tag("MENURUT SUMBER FMT"); X, Y, WW = 76, 430, 928; HH = WW * 744 / 1194
s.cards([dict(x=X, y=Y, w=WW, t=.02, img="fmt-3muka.jpg")]); s.add(f'<div class="a src" id="foto" style="left:76px;top:{Y+HH+12:.0f}px">FOTO: FMT, 21 DIS 2026</div>'); s.fade("foto", .2)
col = [(0, 390), (400, 398), (803, 391)]
for k, (nm, ex, wd, c) in enumerate([("NAJWAN HALIMI", "EXCO BELIA & SUKAN", "Najwan", 1), ("BORHAN AMAN SHAH", "EXCO PERUMAHAN", "Borhan", 0), ("DR. FAHMI NGAH", "EXCO AGAMA ISLAM", "Dr", 2)]):
    t = max(.06, s.at(w(wd))); r = WW / 1194; x0, x1 = X + col[c][0] * r, col[c][1] * r; j = s.nid("fr")
    s.add(f'<div class="a" id="{j}" style="left:{x0:.0f}px;top:{Y}px;width:{x1:.0f}px;height:{HH:.0f}px;border:10px solid {RED};border-radius:8px"></div>'); s.slam(j, t, 1.12)
    if k < 2: s.out(j, s.at(w(["Borhan", "Dr"][k])) - .05, 2 * F)
    i = s.nid("nm"); s.add(f'<div class="a" id="{i}" style="left:76px;top:{1095+k*122}px;width:928px"><span class="an box" style="font-size:78px">{nm}</span><span class="bc" style="font-size:36px;color:#C9CDCB;margin-left:24px;white-space:nowrap">{esc(ex)}</span></div>'); s.wipe(i, t); s.cue("tick", t, 1.4)

s = f.scene("tunggu", w("Tapi"), "cut"); s.flat()
s.head("TAPI", 0.0, 0, 620, 210, align="c"); s.head("TUNGGU DULU", s.at(w("tunggu")), 0, 890, 180, align="c", mode="slam")

s = f.scene("pas", w("PAS") - .08, "push-up"); s.flat(glow=True)
s.head("PAS", .08, 0, 470, 330, align="c"); s.head("ADA CADANGAN", s.at(w("cadangan")), 0, 900, 128, align="c"); s.box("LEBIH MENGEJUTKAN!", s.at(w("mengejutkan")), 0, 1070, 108, align="c", mode="slam"); f.riser(w("mengejutkan"))

s = f.scene("desak", w("Pemuda") - .06, "push-left"); s.plate("parlimen.jpg")
s.tag("KENYATAAN PEMUDA PAS SELANGOR"); s.add('<div class="a src" id="ut" style="left:76px;top:392px">SUMBER: UTUSAN MALAYSIA, 23 DIS 2026</div>'); s.fade("ut", .25)
s.cards([dict(x=100, y=455, w=880, t=.1, img="utusan-pas.jpg", under=s.at(w("mendesak")), line=(528, 247, 282))])
s.head("DEWAN UNDANGAN NEGERI", s.at(w("Dewan")), 0, 1372, 88, align="c"); s.stamp("BUBARKAN!", s.at(w("dibubarkan")), 300, 1130, 150, -7)

s = f.scene("mandat", w("dan"), "push-up"); s.flat()
s.head("KEMBALIKAN", .1, 76, 340, 104); s.head("MANDAT", s.at(w("mandat")), 76, 470, 190); s.box("KEPADA RAKYAT", s.at(w("rakyat", 2)) - .2, 76, 720, 130)
orang(s, s.at(w("dikembalikan")) - .1, .045, 930)

s = f.scene("namun", w("Namun"), "cut"); s.plate("parlimen.jpg")
s.tag("KENYATAAN PERDANA MENTERI"); s.head("NAMUN…", .05, 76, 410, 120)
def baris(y, big, sub, t, red):
    i = s.nid("bs"); s.add(f'<div class="a" id="{i}" style="left:76px;top:{y}px;width:928px;height:230px;background:rgba(10,15,18,.88);border-left:12px solid {RED if red else WHITE}"><div class="a an" style="left:44px;top:24px;font-size:74px">{big}</div><div class="a kick" id="{i}s" style="left:46px;top:150px">{sub}</div></div>'); s.rise(i, t, 34); s.cue("tick", t); return i
b1 = baris(600, "AMIRUDIN JADI MENTERI", "", s.at(w("Amirudin", 2)), True)
s.pill("BELUM BERKUAT KUASA", s.at(w("hanya")), 120, 744, "r", size=34); s.cue("stamp", s.at(w("berkuat")), .5)
s.head("SELEPAS", s.at(w("selepas", 2)), 200, 872, 72, "#C9CDCB"); s.add(f'<svg class="a" id="anak" style="left:100px;top:866px" width="70" height="100" viewBox="0 0 70 100"><path d="M35 96V8M8 36L35 8L62 36" stroke="{RED}" stroke-width="11" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'); s.fade("anak", s.at(w("selepas", 2)))
b2 = baris(1000, "SULTAN LANTIK MB BAHARU", "", s.at(w("Sultan")), False); s.pill("PERKENAN SULTAN SELANGOR", s.at(w("melantik")), 120, 1144, "w", size=34)
s.box("BELUM ADA NAMA RASMI", s.at(w("melantik")) + .35, 76, 1285, 92)

s = f.scene("soal", w("Persoalannya"), "cut"); s.flat()
s.head("PERSOALANNYA", .02, 0, 620, 166, align="c"); s.box("SEKARANG", s.at(w("sekarang", 2)), 0, 870, 190, align="c")

s = f.scene("mandat23", w("Kalau"), "dip"); s.flat()
s.tag("FAKTA", "KEPUTUSAN PRN SELANGOR 2023 · 56 KERUSI")
s.arc([(32, RED, "PH", s.at(w("kerajaan"))), (2, WHITE, "BN", s.at(w("negeri", 2))), (22, BLUE, "PN", s.at(w("masih")))], 56, .12, y=440)
s.box("MASIH DIPERCAYAI RAKYAT?", s.at(w("kepercayaan")), 0, 1290, 86, align="c")

s = f.scene("berani", w("beranikah") - .06, "push-up"); s.flat(glow=True)
s.head("BERANIKAH", .06, 0, 340, 190, align="c", mode="slam"); s.head("HADAPI PILIHAN RAYA", s.at(w("menghadapi")), 0, 590, 112, align="c")
undi(s, .25, [s.at(w("pilihan")), s.at(w("sekali", 2))], 890); s.box("SEKALI LAGI?", s.at(w("sekali", 2)), 0, 1400, 100, align="c")

s = f.scene("esok", w("Kalau", 2) - .06, "push-left"); s.flat()
peta(s, .02, [(0, 0, SEL[0], SEL[1], 760), (.05, 1.7, SEL[0], SEL[1], 600)], y=440, h=800)
s.head("KALAU SELANGOR", .06, 76, 330, 124); s.head("MENGUNDI", s.at(w("mengundi", 2)), 76, 1240, 124); s.box("ESOK", s.at(w("esok")), 590, 1222, 150, mode="slam")

s = f.scene("akhir", w("korang") - .06, "cut"); s.flat(glow=True)
s.head("KORANG RASA?", .04, 0, 340, 170, align="c"); s.scales("PH", "PN", .1, 90, y=660)
s.html = [h.replace(f'rx="6" fill="{WHITE}"/><text x="0" y="152" text-anchor="middle" font-family="Anton" font-size="66" fill="{INK}"', f'rx="6" fill="{BLUE}"/><text x="0" y="152" text-anchor="middle" font-family="Anton" font-size="66" fill="{INK}"') for h in s.html]
s.js = [j for j in s.js if "back.out(1.8)" not in j]; s.film.cues = [c for c in s.film.cues if c["t"] < 80]
i = "akhir-sc2" if '"akhir-sc2"' in "".join(s.html) else [h.split('id="')[1].split('"')[0] for h in s.html if "<line id=" in h][0]
tp, tn, te = s.at(w("PH")), s.at(w("PN")), s.at(w("sejarah")) + .55
s.js.append(f'''{{const q=x=>document.querySelector("#{i}"+x),o={{a:0}},L=330;const put=()=>{{const r=o.a*Math.PI/180,c=Math.cos(r)*L,n=Math.sin(r)*L;q("b").setAttribute("x1",540-c);q("b").setAttribute("y1",60-n);q("b").setAttribute("x2",540+c);q("b").setAttribute("y2",60+n);q("l").setAttribute("transform",`translate(${{540-c}} ${{60-n}})`);q("r").setAttribute("transform",`translate(${{540+c}} ${{60+n}})`);}};put();
tl.fromTo(o,{{a:0}},{{a:-12,duration:.5,ease:"back.out(1.8)",immediateRender:false,onUpdate:put}},{tp:.3f});tl.fromTo(o,{{a:-12}},{{a:12,duration:.5,ease:"back.out(1.8)",immediateRender:false,onUpdate:put}},{tn:.3f});tl.fromTo(o,{{a:12}},{{a:0,duration:.7,ease:"back.out(2.2)",immediateRender:false,onUpdate:put}},{te:.3f});}}''')
s.cue("impact", tp + .1, .6); s.cue("impact", tn + .1, .6)
for k, (tx, c, t) in enumerate([("BERTAHAN?", RED, w("bertahan")), ("CIPTA SEJARAH?", BLUE, w("mencipta"))]):
    n = s.nid("q"); s.add(f'<div class="a" id="{n}" style="left:{k*540}px;width:540px;top:1220px;text-align:center"><span class="an" style="font-size:70px;color:{c}">{tx}</span></div>'); s.rise(n, s.at(t))
s.pill("TULIS KAT KOMEN: PH ATAU PN", te, 0, 1370, "w", "c", 36); s.cue("tick", te, 1.4)
f.write()
