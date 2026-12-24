#!/usr/bin/env python3
"""12 surat peletakan jawatan BN (23 Dis 2026). Label Merah + 3D sets (three/scene.html -> assets/clips). Facts: research/surat-bn-2026.md"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lm import *
END = 58.5; f = Film("KABINET MALAYSIA", END, "24 DISEMBER 2026", transcript="assets/transcript.json", vo_len=55.84); w = f.word
def wa(x):
    """First time a word is spoken inside the current scene s."""
    n = 1
    while w(x, n) < s.start - .1: n += 1
    return s.at(w(x, n))
def shot(s, name, end):
    i = s.nid("vid"); s.back.append(f'<video id="{i}" class="clip" src="assets/clips/{name}.mp4" muted playsinline data-start="0" data-duration="{round(end + .3 - s.start, 2)}" data-track-index="0" data-layout-ignore style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover"></video>')
def swap(s, t, *ids):
    for i in ids: s.out(i, t, 3 * F)
E = [4.70, 11.15, 16.10, 20.55, 25.38, 30.04, 38.05, 45.95, 52.02]
# 1. the letters
s = f.scene("meja", 0); shot(s, "meja", E[0]); a = s.head("ANWAR NAK", 0, 76, 330, 150); b = s.box("TUNGGU SURAT?", w("tunggu"), 76, 510, 150); swap(s, 1.34, a, b)
for k in range(11): s.cue("paper", round(1.52 + k * 2.5 / 11, 3), 1.1)
s.box("12 SURAT", w("12"), 76, 330, 210, mode="slam"); s.head("DAH DISERAHKAN", w("dah"), 76, 604, 128); s.cue("stamp", 4.02, 1.2)
# 2. seven and five
s = f.scene("kerusi", E[0], "push-up"); shot(s, "kerusi", E[1]); a = s.head("7 MENTERI", .1, 76, 330, 180); b = s.box("5 TIMBALAN MENTERI", wa("Lima"), 76, 545, 112); c = s.pill("SEMUA WAKIL BARISAN NASIONAL", wa("Barisan"), 76, 715, "w", size=36); s.cue("impact", s.at(5.52), .6); s.cue("impact", s.at(6.22), .6)
swap(s, wa("menyatakan") - .06, a, b, c); s.head("PENDIRIAN MEREKA", wa("menyatakan") + .1, 76, 340, 126); s.box("RASMI", wa("rasmi"), 76, 500, 190, mode="slam")
for k in range(12): s.cue("tick", s.at(8.3 + k * .19), 1.1)
# 3. four names
s = f.scene("barisan", E[1], "push-left"); shot(s, "barisan", E[2]); s.pill("ANTARANYA", .08, 76, 320, "r", size=40); p = None
for n, x, t0 in (("ZAHID HAMIDI", "Zahid", 11.98), ("TOK MAT", "Tok", 13.2), ("KHALED NORDIN", "Khaled", 13.98), ("AZALINA OTHMAN", "Azalina", 15.0)):
    if p: swap(s, wa(x) - .1, p)
    p = s.head(n, wa(x), 76, 410, 146 if len(n) < 14 else 138); s.cue("impact", s.at(t0), .7)
# 4. on hold
s = f.scene("jam", E[2], "push-up"); shot(s, "jam", E[3]); s.tag("KENYATAAN", "ANWAR IBRAHIM, 22 DIS 2026"); s.head("ROMBAKAN KABINET", wa("Anwar"), 76, 448, 112); s.box("DITANGGUH", wa("menangguhkan"), 76, 582, 124, hit=True)
for k in range(5): s.cue("tick", s.at(18.2 + k * .5), 1.3)
# 5. some would stay
s = f.scene("setuju", E[3], "cut"); shot(s, "setuju", E[4]); s.tag("KENYATAAN", "ANWAR IBRAHIM, 22 DIS 2026"); s.head("ADA YANG SETUJU", wa("bersetuju"), 76, 456, 138); s.box("TERUS BERKHIDMAT", wa("terus"), 76, 620, 124)
for k in range(3): s.cue("tick", s.at(22.8 + k * .28), 1.6)
# 6. last night
s = f.scene("malam", E[4], "push-left"); s.flat(glow=True); s.pill("MALAM TADI", wa("malam"), 76, 320, "r", size=40); s.head("UMNO TAMPIL", wa("UMNO"), 76, 410, 160)
s.cards([dict(x=60, y=640, w=960, t=wa("tampil"), img="fmt.jpg"), dict(x=60, y=1050, w=960, t=wa("satu"), img="utusan.jpg", under=wa("cukup"), line=(22, 222, 830))]); s.box("CUKUP TAJAM", wa("cukup") + .15, 0, 1390, 150, align="c", mode="slam")
# 7. the block does not split (his claim)
s = f.scene("baji", E[5], "push-up"); shot(s, "baji", E[6]); s.tag("DAKWAAN", "ASYRAF WAJDI, SETIAUSAHA AGUNG UMNO"); a = s.head("ASYRAF WAJDI", wa("Asyraf"), 76, 456, 160); swap(s, wa("cubaan") - .08, a)
a = s.head("CUBAAN MEMECAH", wa("cubaan") + .06, 76, 448, 104); b = s.head("PIMPINAN UMNO", wa("kepimpinan"), 76, 562, 104); swap(s, wa("telah") - .04, a, b); s.box("TELAH GAGAL", wa("gagal") - .06, 76, 470, 180, mode="slam")
for t in (33.8, 35.55, 36.62): s.cue("impact", s.at(t), .8)
s.cue("stamp", s.at(38.0) - .02, .9)
# 8. 40 of 126
s = f.scene("parlimen", E[6], "push-left"); shot(s, "parlimen", E[7]); s.tag("KENYATAAN", "ASYRAF WAJDI, 23 DIS 2026"); a = s.head("KEDUDUKAN DAP", wa("kedudukan"), 76, 456, 146); swap(s, wa("empat") - .06, a)
s.box("DAP: 40 KERUSI", wa("empat") + .06, 76, 456, 150, hit=True); s.head("DARIPADA 126 SOKONGAN", wa("daripada"), 76, 640, 100); s.pill("ANGKA 126 DIUMUMKAN ANWAR", wa("sokongan") + .1, 76, 780, "w", size=34); s.cue("count", s.at(38.2), 1.2); s.cue("count", s.at(42.88), 1.5)
# 9. who fills the seats
s = f.scene("kosong", E[7], "push-up"); shot(s, "kosong", E[8]); a = s.pill("PERSOALANNYA", wa("persoalannya"), 76, 320, "r", size=40); b = s.head("WAKIL BN BERUNDUR", wa("pengunduran"), 76, 410, 124); swap(s, wa("adakah") - .04, b)
s.head("DAP DAPAT LEBIH", wa("DAP"), 76, 410, 142); s.box("BANYAK JAWATAN?", wa("banyak"), 76, 576, 120)
for k in range(12): s.cue("tick", s.at(49.35 + k * .17), 1)
# 10. the box
s = f.scene("kotak", E[8], "dip"); shot(s, "kotak", END); s.head("ATAU ANWAR", .1, 76, 326, 112); s.head("MASIH ADA", wa("masih"), 76, 452, 112); s.box("KEJUTAN?", s.at(54.2), 76, 588, 132, mode="slam"); s.cue("stamp", s.at(56.15), 1); s.pill("KAU RASA APA? KOMEN", s.at(56.5), 0, 1480, "w", "c", 40)
f.write()
