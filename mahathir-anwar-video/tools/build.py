#!/usr/bin/env python3
"""Mahathir x Anwar, 1998-2022. Style Label Merah with 3D "papan catur kuasa" shots (three/scene.html -> assets/clips).
Facts and sources: research/mahathir-anwar.md"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lm import *
f = Film("MAHATHIR × ANWAR", 71.2, "1998-2022", transcript="assets/transcript.json", vo_len=68.88); w = f.word
SHOTS = {}
def shot(s, name, end):
    """3D clip as the scene's background, always covering the push tail."""
    i = s.nid("vid"); d = round(end + .3 - s.start, 2); SHOTS[name] = (s.start, round(end + .33, 2))
    s.back.append(f'<video id="{i}" class="clip" src="assets/clips/{name}.mp4" muted playsinline data-start="0" data-duration="{d}" data-track-index="0" data-layout-ignore style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover"></video>')
def foto(s, img, x, y, wd, ht, t, name="", sub="", pos="50% 0", red=False, rot=0):
    i = s.nid("ft"); bar = f'<div class="an" style="position:absolute;left:0;right:0;bottom:0;height:92px;background:{RED if red else INK};font-size:62px;line-height:88px;text-align:center">{name}</div>' if name else ""
    s.add(f'<div class="a" id="{i}" style="left:{x}px;top:{y}px;width:{wd}px;height:{ht}px;border:8px solid {WHITE};border-radius:12px;overflow:hidden;background:#111;box-shadow:0 26px 70px rgba(0,0,0,.65)"><img src="assets/img/{img}" alt="" style="display:block;width:100%;height:{ht-16-(92 if name else 0)}px;object-fit:cover;object-position:{pos}">{bar}</div>')
    if rot: s.js.append(f'tl.set("#{i}",{{rotation:{rot}}},0);')
    s.slam(i, t, 1.14, 5 * F); s.cue("paper", t, 1.3)
    if sub: s.pill(sub, t + .25, x, y + ht + 20, "d")
    return i

# 1. hook
s = f.scene("pecat", 0); E1 = w("akhirnya") - .06; shot(s, "pecat", E1)
s.head("ORANG YANG", 0.0, 76, 340, 130); s.box("PECAT KAU", w("pecat"), 76, 500, 200, hit=True)
s.pill("TIMBALAN PERDANA MENTERI", w("timbalan"), 76, 770, "w", size=38); s.cue("stamp", w("pecat") + .55, .8)
# 2.
s = f.scene("sokong", E1, "cut"); E2 = w("Itulah") - .06; shot(s, "sokong", E2)
s.head("KAU SOKONG", s.at(w("sokong")), 76, 340, 170); s.head("JADI", s.at(w("menjadi", 2)), 76, 560, 120); s.box("PERDANA MENTERI", s.at(w("Perdana", 2)), 288, 560, 104); s.cue("impact", s.at(7.19), .7)
s.pill("SEKALI LAGI", s.at(w("sekali")), 76, 745, "w", size=44); s.cue("tick", s.at(w("sekali")), 1.4)
# 3. title
s = f.scene("tajuk", E2, "push-up"); s.plate("putrajaya.jpg")
s.head("KISAH LUAR BIASA", s.at(w("luar")) - .3, 0, 340, 136, align="c")
foto(s, "mahathir18.jpg", 60, 560, 470, 610, s.at(w("Mahathir")), "MAHATHIR", red=True, rot=-2); foto(s, "anwar26.jpg", 550, 560, 470, 610, s.at(w("Anwar")), "ANWAR", rot=2)
s.box("1998 – 2022", s.at(w("Ibrahim")), 0, 1240, 130, align="c", hit=True)
# 4. protege
s = f.scene("didik", w("Dulu") - .06, "push-left"); s.flat()
s.head("DULU…", .06, 76, 330, 150)
foto(s, "mahathir95.jpg", 60, 560, 470, 600, .25, "PERDANA MENTERI", red=True); foto(s, "anwar98.jpg", 550, 560, 470, 600, s.at(w("Anwar", 2)), "TIMBALAN PM", pos="60% 0")
s.box("ANAK DIDIK", s.at(w("anak")), 0, 1200, 160, align="c", hit=True)
s.add('<div class="a src" id="kr1" style="left:0;right:0;text-align:center;top:1416px;text-transform:none">Foto: PMO Malaysia, 1995 · Jabatan Pertahanan AS, April 1998</div>'); s.fade("kr1", .5)
# 5. successor
s = f.scene("pengganti", w("malah") - .06, "push-up"); E5 = w("Namun") - .06; shot(s, "pengganti", E5)
s.head("DILIHAT SEBAGAI", s.at(w("dilihat")), 76, 340, 110); s.box("BAKAL PENGGANTI", s.at(w("bakal")), 76, 480, 126, hit=False); s.cue("impact", s.at(18.3), .5)
s.pill("SELANGKAH DARI KERUSI", s.at(w("penggantinya")), 76, 680, "w", size=36)
# 6. the date
s = f.scene("tarikh", E5, "cut"); s.flat(glow=True)
s.add(f'''<div class="a" id="kal" style="left:190px;top:400px;width:700px;height:860px"><div class="a" style="inset:0;background:#d9d6cc;border-radius:18px;transform:translate(10px,14px)"></div><div class="a paper" style="inset:0;border-radius:18px"></div>
<div class="a" style="left:0;top:0;width:700px;height:190px;background:{RED};border-radius:18px 18px 0 0"></div><div class="a" style="left:150px;top:-34px;width:34px;height:90px;border-radius:17px;background:#c9cdcb"></div><div class="a" style="left:516px;top:-34px;width:34px;height:90px;border-radius:17px;background:#c9cdcb"></div>
<div class="a an" id="kal-b" style="left:0;right:0;top:44px;text-align:center;font-size:104px;color:{WHITE}">SEPTEMBER</div><div class="a an" id="kal-h" style="left:0;right:0;top:150px;text-align:center;font-size:470px;color:{INK}">2</div><div class="a an" id="kal-t" style="left:0;right:0;top:690px;text-align:center;font-size:110px;color:{INK}">1998</div>
<svg class="a" id="kal-o" data-layout-ignore style="left:80px;top:180px" width="540" height="540" viewBox="0 0 440 460"><path id="kal-p" d="M330 40C180 -10 30 70 25 230S130 440 240 430S430 330 405 190S270 20 150 60" fill="none" stroke="{RED}" stroke-width="16" stroke-linecap="round" pathLength="100" stroke-dasharray="100 100"/></svg></div>''')
s.rise("kal", .02, 60, 7 * F); s.slam("kal-h", s.at(w("2")), 1.35); s.cue("impact", s.at(w("2")), .6); s.rise("kal-b", s.at(w("September")), 14); s.cue("tick", s.at(w("September"))); s.rise("kal-t", s.at(w("1998")), 14); s.cue("tick", s.at(w("1998")))
s.tw("#kal-p", dict(strokeDashoffset=100, opacity=1), dict(strokeDashoffset=0, opacity=1), s.at(21.55), .5, "power2.inOut"); s.cue("marker", s.at(21.55), 1.3)
s.crack(540, 830, s.at(w("galanya") if any(x["text"].startswith("galanya") for x in f.words) else 23.56) , r=600, n=11); s.box("SEGALANYA BERUBAH", s.at(w("segala")), 0, 1290, 118, align="c", hit=False); f.riser(23.5)
# 7. sacked, jailed
s = f.scene("jatuh", w("Anwar", 3) - .2, "push-up"); E7 = w("Gelombang") - .06; shot(s, "jatuh", E7)
a = s.head("DIPECAT", s.at(w("dipecat")), 0, 340, 250, align="c", mode="slam"); s.out(a, s.at(w("dipenjarakan")) - .08, 2 * F)
s.box("DIPENJARA", s.at(w("dipenjarakan")), 0, 330, 220, align="c", hit=True); s.pill("20 SEPTEMBER 1998: DITAHAN", s.at(w("kemudian")), 0, 1450, "w", "c", 36); s.cue("stamp", s.at(w("dipenjarakan")) + .02, .9)
# 8. reformasi
s = f.scene("reform", E7, "push-left"); s.plate("protes.jpg", 1.16)
s.head("GELOMBANG", .08, 76, 330, 130); s.box("REFORMASI", s.at(w("reformasi")), 76, 490, 204, mode="slam"); s.head("GEGAR NEGARA", s.at(w("menggegarkan")), 76, 1190, 150)
s.pill("PROTES DI KUALA LUMPUR, APRIL 1999", .5, 76, 1390, "d")
# 9. 18 years
s = f.scene("lapan", w("Tapi") - .06, "cut"); s.flat()
s.head("TAPI", .02, 0, 340, 120, align="c")
s.add(f'<div class="a an" id="thn" style="left:0;right:0;text-align:center;top:500px;font-size:420px;line-height:1.05">1998</div><div class="a" id="bar0" style="left:90px;top:1010px;width:900px;height:14px;background:#33393a;border-radius:7px"></div><div class="a" id="bar1" style="left:90px;top:1010px;width:900px;height:14px;background:{RED};border-radius:7px"></div>' + "".join(f'<div class="a" style="left:{88+50*k}px;top:996px;width:4px;height:42px;background:#5a6060"></div>' for k in range(19)))
s.fade("thn", .1); t0 = s.at(w("berlaku")); s.js.append(f'{{const e=document.querySelector("#thn"),o={{v:1998}};tl.fromTo(o,{{v:1998}},{{v:2016,duration:1.5,ease:"power2.inOut",onUpdate:()=>e.textContent=Math.round(o.v)}},{t0});}}'); s.tw("#bar1", dict(scaleX=0, transformOrigin="0% 50%"), dict(scaleX=1), t0, 1.5, "power2.inOut"); s.cue("count", t0, 1.4); s.cue("count", t0 + .7, 1.4)
s.box("18 TAHUN KEMUDIAN", s.at(w("18")), 0, 1100, 120, align="c"); s.head("RAMAI TAK SANGKA", s.at(w("ramai")), 0, 1290, 110, align="c")
# 10. handshake
s = f.scene("salam", w("Pada", 2) - .06, "push-up"); s.plate("mahkamah.jpg")
s.tag("FAKTA", "REUTERS / THE EXPRESS TRIBUNE, 5 SEPT 2016"); s.cards([dict(x=76, y=460, w=928, t=.15, img="tribune.jpg", under=s.at(w("kedua")), line=(42, 370, 590))])
i = foto(s, "salam.jpg", 60, 640, 960, 640, s.at(w("kembali")), pos="50% 50%"); 
s.add(f'<svg class="a" id="bul" data-layout-ignore style="left:395px;top:985px" width="400" height="270" viewBox="0 0 400 270"><path id="bul-p" d="M300 30C170 -5 25 45 22 135S140 255 235 245S385 190 375 110S250 10 130 45" fill="none" stroke="{RED}" stroke-width="13" stroke-linecap="round" pathLength="100" stroke-dasharray="100 100"/></svg>'); s.fade("bul", s.at(w("bersalaman")) - .02, F); s.tw("#bul-p", dict(strokeDashoffset=100), dict(strokeDashoffset=0), s.at(w("bersalaman")), .4, "power2.inOut"); s.cue("marker", s.at(w("bersalaman")), 1.2)
s.box("BERSALAMAN", s.at(w("bersalaman")) + .15, 76, 1305, 130, hit=True); s.pill("KOMPLEKS MAHKAMAH KUALA LUMPUR", s.at(w("mahkamah")), 76, 1490, "w", size=40)
# 11. join forces
s = f.scene("najib", w("Demi") - .06, "push-left"); E11 = w("Mereka") - .06; shot(s, "najib", E11)
a = s.head("DEMI TUMBANGKAN", .1, 76, 340, 124); b = s.box("NAJIB RAZAK", s.at(w("Najib")), 76, 490, 180)
for k in (a, b): s.out(k, s.at(w("dua")) - .08, 3 * F)
s.head("DUA MUSUH", s.at(w("dua")), 76, 340, 190); s.box("BERGABUNG", s.at(w("bergabung")), 76, 570, 190, hit=True)
# 12. GE14
s = f.scene("pru", E11, "cut"); E12 = w("dengan") + .62; shot(s, "pru", E12)
s.head("CIPTA SEJARAH", s.at(w("mencipta")), 76, 340, 150); s.cue("impact", s.at(45.2), .9); s.box("PRU14", s.at(w("PRU")), 76, 530, 220); s.pill("9 MEI 2018", s.at(w("PRU")) + .2, 672, 640, "w", size=44)
# 13. the promise
s = f.scene("janji", E12, "push-up"); E13 = w("Namun", 2) - .06; shot(s, "janji", E13)
s.head("MAHATHIR DIJANGKA", s.at(w("Mahathir", 3)), 76, 340, 112); s.head("SERAH KUASA", s.at(w("menyerahkan")), 76, 480, 170); s.box("KEPADA ANWAR", s.at(w("kepada")), 76, 690, 122)
# 14. collapse
s = f.scene("tumbang", E13, "cut"); E14 = w("Dan", 2) - .06; shot(s, "tumbang", E14)
s.head("NAMUN…", .04, 76, 340, 150); a = s.head("SEBELUM ITU BERLAKU", s.at(w("sebelum")), 76, 540, 104, "#C9CDCB"); s.out(a, s.at(w("kerajaan", 2)) - .05, 3 * F)
s.head("KERAJAAN MEREKA", s.at(w("kerajaan", 2)), 76, 540, 118); s.box("TUMBANG", s.at(w("tumbang")), 76, 690, 220, mode="slam"); s.cue("stamp", s.at(53.8), .7)
s.head("2020", s.at(w("2020")), 76, 960, 190); s.pill("FEBRUARI", s.at(w("2020")) + .2, 500, 1040, "w", size=36)
# 15. prime minister
s = f.scene("pm", E14, "push-up"); E15 = w("Persoalannya") - .06; shot(s, "pm", E15)
s.head("DAN AKHIRNYA…", s.at(w("akhirnya", 3)) - .1, 0, 340, 120, align="c"); s.box("PERDANA MENTERI", s.at(w("Perdana", 3)), 0, 490, 136, align="c", hit=True); s.pill("PM KE-10", s.at(w("Menteri", 3)) + .1, 0, 690, "w", "c", 44); s.pill("24 NOVEMBER 2022", s.at(w("2022")), 0, 1400, "w", "c", 64)
# 16. did they ever make peace?
s = f.scene("damai", E15, "cut"); s.flat(glow=True)
s.head("BENAR-BENAR", s.at(w("benar")), 0, 340, 130, align="c"); s.box("PERNAH BERDAMAI?", s.at(w("pernah", 2)), 0, 500, 124, align="c", mode="slam")
s.cards([dict(x=60, y=800, w=960, t=.1, img="nst.jpg", under=s.at(w("adakah")), line=(42, 236, 610))])
s.add('<div class="a src" id="kr3" style="left:0;right:0;text-align:center;top:1250px">KENYATAAN MAHATHIR PADA HARI BERSALAMAN</div>'); s.fade("kr3", .5); s.pill("DR M: BUKAN BERDAMAI DENGAN ANWAR", s.at(w("adakah")) + .3, 0, 1310, "r", "c", 40)
# 17. or did they need each other?
s = f.scene("akhir", w("Atau") - .06, "push-left"); shot(s, "akhir", 71.2)
s.head("ATAU SEKADAR", .08, 0, 320, 112, align="c"); s.box("SALING PERLU?", s.at(w("memerlukan")), 0, 446, 150, align="c", hit=True); s.head("MATLAMAT MASING-MASING", s.at(w("matlamat")), 0, 652, 84, align="c")
s.pill("KORANG RASA MACAM MANA? KOMEN", s.at(w("masing", 2)) + .45 if sum(x["text"].strip(",.?-").lower() == "masing" for x in f.words) > 1 else s.at(68.65), 0, 1490, "w", "c", 36); s.cue("tick", s.at(68.65), 1.4)
f.write()
print(" ".join(f"{n} {a:.2f} {b:.2f}" for n, (a, b) in SHOTS.items()))
