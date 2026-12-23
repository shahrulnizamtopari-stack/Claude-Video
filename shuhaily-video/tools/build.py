#!/usr/bin/env python3
"""Kes Mohd Shuhaily (bekas KP AKPS). Label Merah + 3D office sets (three/scene.html -> assets/clips).
Only what was said in court or on record; see research/shuhaily-akps.md."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lm import *
f = Film("KES MOHD SHUHAILY", 81.2, "KES MASIH BERJALAN", transcript="assets/transcript.json", vo_len=78.56); w = f.word
def wa(x):
    """First time a word is spoken inside the current scene s."""
    n = 1
    while w(x, n) < s.start - .1: n += 1
    return w(x, n)
def shot(s, name, end):
    """3D clip behind the scene, always covering the push tail (clip starts .04 s early)."""
    i = s.nid("vid")
    s.back.append(f'<video id="{i}" class="clip" src="assets/clips/{name}.mp4" muted playsinline data-start="0" data-duration="{round(end + .3 - s.start, 2)}" data-track-index="0" data-layout-ignore style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover"></video>')
def foto(s, img, x, y, wd, ht, t, pos="50% 0"):
    i = s.nid("ft"); s.add(f'<div class="a" id="{i}" style="left:{x}px;top:{y}px;width:{wd}px;height:{ht}px;border:8px solid {WHITE};border-radius:12px;overflow:hidden;background:#111;box-shadow:0 26px 70px rgba(0,0,0,.65)"><img src="assets/img/{img}" alt="" style="display:block;width:100%;height:100%;object-fit:cover;object-position:{pos}"></div>')
    s.slam(i, t, 1.12, 6 * F); s.cue("paper", t, 1.3)
def leaf(s, month, day, sub, y=330, z=1):
    """One calendar page; returns its id."""
    i = s.nid("kal"); s.add(f'''<div class="a" id="{i}" style="left:220px;top:{y}px;width:640px;height:790px;z-index:{z}"><div class="a paper" style="inset:0;border-radius:18px"></div>
<div class="a" style="left:0;top:0;width:640px;height:180px;background:{RED};border-radius:18px 18px 0 0"></div><div class="a an" style="left:0;right:0;top:42px;text-align:center;font-size:92px;color:{WHITE}">{month}</div>
<div class="a an" style="left:0;right:0;top:150px;text-align:center;font-size:430px;color:{INK}">{day}</div><div class="a an" style="left:0;right:0;top:650px;text-align:center;font-size:84px;color:{INK}">{sub}</div></div>'''); return i
def rings(s, y=330):
    s.add("".join(f'<div class="a" style="left:{x}px;top:{y-34}px;width:32px;height:72px;border-radius:16px;background:#c9cdcb;z-index:9"></div>' for x in (290, 758)))
def swap(s, t, *ids):
    for i in ids: s.out(i, t, 3 * F)

# 1. then / now
E = [5.94, 12.4, 16.88, 20.72, 27.38, 30.38, 36.68, 40.84, 46.14, 49.56, 53.2, 60.98, 67.4, 73.08, 75.7]
s = f.scene("meja", 0); shot(s, "meja", E[0])
a = s.pill("DULU", 0, 76, 320, "w", size=40); b = s.head("KETUA SIASATAN", w("ketua"), 76, 410, 146); c = s.head("JENAYAH", w("jenayah"), 76, 580, 146); swap(s, w("Sekarang") - .1, a, b, c)
s.pill("SEKARANG", w("Sekarang"), 76, 320, "r", size=40); s.box("DITAHAN KERJA", w("ditahan"), 76, 430, 162, mode="slam"); s.cue("stamp", 5.02, .6)
# 2. who
s = f.scene("pintu", E[0], "push-up"); shot(s, "pintu", E[1])
s.head("MOHD SHUHAILY", s.at(wa("Mohd")), 76, 330, 150); s.box("BEKAS KETUA PENGARAH AKPS", s.at(wa("bekas")), 76, 512, 78); s.pill("AGENSI KAWALAN DAN PERLINDUNGAN SEMPADAN MALAYSIA", s.at(wa("agensi")), 76, 640, "w", size=28); s.cue("impact", s.at(11.5), .55)
# 3. where
s = f.scene("klia", E[1], "push-left"); s.plate("klia.jpg", 1.12); s.head("CERITANYA BERMULA", .06, 76, 340, 118)
rows = [("28 SEPTEMBER", w("28")), ("KLIA", w("KLIA")), ("TERMINAL 1", w("Terminal"))]
s.add(f'<div class="a" id="bd" style="left:60px;top:560px;width:960px;height:560px;background:#0c0e0f;border:6px solid #2c3234;border-radius:16px;box-shadow:0 30px 80px rgba(0,0,0,.7)"><div class="a kick" style="left:36px;top:26px;color:{YELLOW}">TARIKH DAN LOKASI</div></div>'); s.rise("bd", .1, 40, 7 * F)
for r, (txt, t) in enumerate(rows):
    txt = txt.ljust(12); s.add("".join(f'<div class="a an" style="left:{96+74*k}px;top:{650+148*r}px;width:68px;height:126px;background:linear-gradient(#22282a 49.4%,#070808 49.5%,#070808 50.6%,#1b2022 50.7%);border-radius:8px;text-align:center;font-size:92px;line-height:122px;color:{YELLOW if r==0 else WHITE}"><span id="fl{r}-{k}"></span></div>' for k in range(12)))
    s.js.append(f'{{const T={json.dumps(txt)},A="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",e=[...Array(12).keys()].map(k=>document.querySelector("#fl{r}-"+k)),o={{p:0}},go=()=>e.forEach((x,k)=>{{const q=o.p*17-k*.75;x.textContent=o.p==0||T[k]==" "&&q>3?"":q>=5?T[k]:q<0?"":A[(k*7+{r*5}+Math.floor(q*2.2))%36]}});go();tl.fromTo(o,{{p:0}},{{p:1,duration:.95,ease:"none",onUpdate:go}},{max(.1, round(s.at(t)-.25,3))});}}'); s.cue("count", max(.1, s.at(t) - .25), 1.5)
# 4. the charge
s = f.scene("tuduh", E[2], "push-up"); s.flat(glow=True); s.tag("DAKWAAN", "PERTUDUHAN DI MAHKAMAH, DILAPOR BERNAMA"); s.box("DIDAKWA", s.at(wa("didakwa")), 76, 456, 170, hit=True)
s.document(["Sengaja menyebabkan", "kecederaan kepada", "dua anggota polis.", "KLIA Terminal 1, Kaunter J.", "Seksyen 323, Kanun Keseksaan"], [(1, s.at(wa("mencederakan")) + .1), (2, s.at(wa("dua"))), (3, s.at(wa("Kaunter")))], .25, x=76, y=720, w=928, size=52, title="PERTUDUHAN (RINGKASAN)")
# 5. court
s = f.scene("kandang", E[3], "push-left"); shot(s, "kandang", E[4]); s.pill("21 OKTOBER 2026", s.at(wa("21")), 76, 320, "w", size=40)
a = s.head("MAHKAMAH MAJISTRET", s.at(wa("mahkamah")), 76, 410, 102); b = s.head("SEPANG", s.at(wa("sepang")), 76, 545, 130); swap(s, s.at(wa("Dua")) - .1, a, b)
a = s.head("DUA PERTUDUHAN", s.at(wa("Dua")), 76, 410, 146); s.cue("impact", s.at(24.78), .8); s.cue("impact", s.at(25.12), .9); swap(s, s.at(wa("Jawapan")) - .06, a)
s.head("DIA MENGAKU", s.at(wa("Jawapan")) + .1, 76, 410, 120); s.box("TIDAK BERSALAH", s.at(wa("Tidak")), 76, 545, 130, hit=True)
# 6. one after another
s = f.scene("domino", E[4], "push-up"); shot(s, "domino", E[5]); s.head("SATU DEMI SATU", s.at(wa("satu")), 76, 340, 150); s.box("BERUBAH", s.at(wa("berubah")), 76, 525, 170)
for k in range(8): s.cue("tick", s.at(28.62 + .15 * k), 1.2)
s.cue("stamp", s.at(30.18), 1)
# 7. two dates
s = f.scene("kal", E[5], "cut"); s.plate("akps-plate.jpg", 1.1); s.add('<div class="a" style="inset:0;background:radial-gradient(ellipse 80% 50% at 50% 40%,rgba(120,28,20,.35),transparent 72%)" data-layout-ignore></div>')
T2 = s.at(33.56); k2 = leaf(s, "DISEMBER", "7", "2026", z=1); k1 = leaf(s, "NOVEMBER", "24", "2026", z=2); rings(s)
s.rise(k1, .02, 50, 6 * F); s.js.append(f'tl.set("#{k2}",{{opacity:0}},0);tl.set("#{k2}",{{opacity:1}},{T2-.2});')
s.tw("#" + k1, dict(rotation=0, x=0, transformOrigin="8% 4%"), dict(rotation=-38, x=-1150), T2 - .12, .5, "power2.in", ',immediateRender:false'); s.cue("paper", T2 - .1, 2)
a = s.box("TAMAT DI AKPS", s.at(wa("tamat")) - .5, 0, 1190, 150, align="c", hit=True); s.js.append(f'tl.to("#{a}-w",{{opacity:0,duration:.1}},{T2-.1});')
s.head("LAPOR DIRI", s.at(wa("lapor")), 0, 1170, 150, align="c"); s.box("BUKIT AMAN", s.at(wa("Bukit")), 0, 1350, 130, align="c")
# 8. the letter
s = f.scene("surat", E[6], "push-up"); shot(s, "surat", E[7]); s.tag("MENURUT PEGUAM", "PROSIDING MAHKAMAH, 23 DIS 2026"); a = s.head("HARI YANG SAMA", s.at(wa("hari")), 76, 456, 140); swap(s, s.at(39.82), a)
s.cue("stamp", s.at(39.74), 1.2); s.box("TAHAN KERJA", s.at(wa("tahan")) - .06, 76, 462, 160); f.riser(39.7)
# 9. locked out
s = f.scene("kabinet", E[7], "cut"); shot(s, "kabinet", E[8]); a = s.head("SATU LAGI MASALAH", s.at(wa("ada")), 76, 340, 122); swap(s, s.at(wa("Peguam")) - .06, a)
s.tag("MENURUT PEGUAM", t=s.at(wa("Peguam"))); s.head("TIADA AKSES", s.at(wa("tak")), 76, 408, 134); s.box("DOKUMEN AKPS", s.at(wa("dokumen")) + .1, 76, 562, 106)
for t in (43.5, 43.78, 44.06, 44.48): s.cue("impact", s.at(t), .35)
s.cue("stamp", s.at(45.12), 1.1)
# 10. asks the court
s = f.scene("mohon", E[8], "push-left"); s.flat(glow=True); s.tag("FAKTA", "UTUSAN MALAYSIA, 23 DIS 2026"); s.cards([dict(x=60, y=480, w=960, t=.1, img="utusan.jpg", under=s.at(wa("benarkan")), line=(18, 316, 850))])
s.box("MINTA MAHKAMAH", s.at(wa("minta")), 0, 990, 124, align="c"); s.head("BENARKAN DOKUMEN DISERAH", s.at(wa("benarkan")), 0, 1175, 86, align="c")
# 11. before he was charged
s = f.scene("sidang", E[9], "push-up"); s.flat(); s.pill("1 OKTOBER 2026", s.at(wa("1")), 76, 320, "w", size=40); s.head("SEBELUM DIDAKWA", s.at(wa("sebelum")), 76, 422, 128); foto(s, "sidang.jpg", 60, 610, 960, 640, .1, "50% 50%"); s.head("DIA PERNAH CAKAP…", s.at(wa("pernah")) - .1, 76, 1290, 120)
# 12. his words
s = f.scene("petikan", E[10], "dip"); shot(s, "petikan", E[11]); s.tag("KENYATAAN", "SIDANG MEDIA MOHD SHUHAILY, 1 OKT 2026")
a = s.head("“UNTUK MENGUBAH SESUATU,", .06, 76, 460, 84); b = s.head("IA MEMPUNYAI HARGA.", s.at(wa("ia")) - .2, 76, 580, 124); swap(s, s.at(wa("Dan")) - .06, a, b)
s.head("DAN SEKIRANYA HARGA ITU", s.at(wa("Dan")) + .06, 76, 456, 84); s.head("ADALAH DIRI SAYA,", s.at(wa("adalah")), 76, 556, 104); s.head("MAKA SAYA BAYAR", s.at(wa("maka")), 76, 680, 104); s.box("DENGAN DIRI SAYA.”", s.at(wa("dengan")), 76, 808, 100)
# 13. nothing left on the desk
s = f.scene("kosong", E[11], "dip"); shot(s, "kosong", E[12]); a = s.pill("HARI INI", .06, 76, 320, "w", size=40); b = s.head("JAWATAN, DAH TAK ADA", s.at(wa("jawatan")), 76, 410, 106); c = s.head("KERJA, DITAHAN", s.at(wa("Kerja")), 76, 540, 136); s.cue("paper", s.at(62.6), 1); s.cue("stamp", s.at(63.8), .5); swap(s, s.at(wa("Sedangkan")) - .1, a, b, c)
s.head("KES INI", s.at(wa("kes")), 76, 350, 130); s.box("BELUM DIBICARAKAN", s.at(wa("belum")), 76, 510, 124, hit=True)
# 14. the court decides
s = f.scene("neraca", E[12], "push-up"); shot(s, "neraca", E[13]); s.head("BETUL ATAU SALAH", .08, 0, 340, 136, align="c"); s.box("BIAR MAHKAMAH TENTUKAN", s.at(wa("biar")), 0, 512, 94, align="c"); s.pill("UNTUK DIA, DAN DUA ANGGOTA POLIS", s.at(wa("Untuk")), 0, 672, "w", "c", 36); s.cue("tick", s.at(70.66), 1.2); s.cue("tick", s.at(71.72), 1.2)
# 15. next date
s = f.scene("jan", E[13], "push-left"); s.flat(glow=True); k = leaf(s, "JANUARI", "21", "2027"); rings(s); s.rise(k, .03, 50, 6 * F); s.cue("paper", .05, 1.6); s.box("KES BERSAMBUNG", s.at(wa("kes")), 0, 1200, 128, align="c")
# 16. lights out
s = f.scene("padam", E[14], "dip"); shot(s, "padam", 81.2); s.head("HARGA ITU…", s.at(wa("harga")), 0, 380, 150, align="c"); s.box("DAH MULA DIBAYAR", s.at(wa("dah")), 0, 560, 130, align="c"); s.cue("tick", s.at(77.9), 1.8); s.pill("FOLLOW UNTUK SAMBUNGAN", s.at(79.3), 0, 1500, "w", "c", 34)
f.write()
