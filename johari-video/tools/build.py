#!/usr/bin/env python3
"""Johari stays, UMNO says it is out (24 Dis 2026). Third film after surat-video and titah-video. Label Merah + 3D sets (three/scene.html -> assets/clips).
Gold light = decree, red light = party. Asyraf's reading of the constitution is tagged KENYATAAN, never FAKTA. Facts: research/surat-bn-2026.md"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lm import *
END = 57.6; f = Film("KEMELUT UMNO", END, "24 DISEMBER 2026", transcript="assets/transcript.json", vo_len=55.2); w = f.word
def wa(x):
    """First time a word is spoken inside the current scene s."""
    n = 1
    while w(x, n) < s.start - .1: n += 1
    return s.at(w(x, n))
def shot(s, name, end):
    i = s.nid("vid"); s.back.append(f'<video id="{i}" class="clip" src="assets/clips/{name}.mp4" muted playsinline data-start="0" data-duration="{round(min(end + .3, END) - s.start, 2)}" data-track-index="0" data-layout-ignore style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover"></video>')
def swap(s, t, *ids):
    for i in ids: s.out(i, t, 3 * F)
E = [4.60, 8.10, 11.25, 17.20, 20.75, 27.95, 32.50, 35.55, 37.10, 40.75, 44.05, 48.50, 52.45]
SRC = "ASYRAF WAJDI, DAGANGNEWS, 24 DIS 2026"
# 1. the praise
s = f.scene("puji", 0); shot(s, "puji", E[0]); a = s.head("BARU JE DIPUJI", 0, 76, 300, 140); b = s.box("JOHARI GHANI", 0, 76, 470, 150, mode="slam"); s.js.clear(); swap(s, 2.78, a, b); s.head("PALING", wa("paling"), 76, 300, 150); s.box("GENTLEMAN?", 3.08, 76, 480, 176, mode="slam"); s.cue("stamp", 3.12, 1.2)
# 2. then this man
s = f.scene("muncul", E[0], "cut"); shot(s, "muncul", E[1]); a = s.head("TIBA-TIBA…", s.at(4.7), 76, 318, 190); swap(s, wa("Asyraf") - .08, a); s.head("ASYRAF WAJDI", wa("Asyraf") - .04, 76, 300, 150, mode="slam"); s.box("KELUAR KENYATAAN!", s.at(7.4), 76, 480, 124, hit=True); s.cue("stamp", s.at(6.92), 1.3); f.riser(6.90)
# 3. the drama goes on
s = f.scene("drama", E[1], "push-up"); shot(s, "drama", E[2]); s.head("DRAMA POLITIK", wa("drama"), 76, 318, 150); s.box("BELUM BERAKHIR", s.at(10.26), 76, 500, 138, mode="slam"); s.cue("whoosh", s.at(10.5), .8)
# 4. he stays
s = f.scene("titah", E[2], "push-left"); shot(s, "titah", E[3]); s.tag("FAKTA", "SINAR HARIAN, 24 DIS 2026", y=306); a = s.head("JOHARI GHANI", wa("Johari"), 76, 418, 150); s.cue("impact", s.at(11.86), .7); swap(s, wa("menjunjung") - .06, a)
s.head("JUNJUNG TITAH AGONG", wa("menjunjung"), 76, 418, 104); s.box("TERUS BERKHIDMAT", wa("terus"), 76, 548, 122, hit=True); s.cue("paper", s.at(14.22), 1.4)
# 5. two positions
s = f.scene("beza", E[3], "push-up"); shot(s, "beza", E[4]); s.head("SETIAUSAHA AGUNG UMNO", wa("Setiausaha"), 76, 318, 96); s.cue("impact", s.at(17.88), .9); s.box("PENDIRIAN BERBEZA", s.at(20.0), 76, 454, 122, mode="slam"); s.cue("stamp", s.at(20.04), 1.2)
# 6. twelve letters
s = f.scene("surat", E[4], "push-left"); shot(s, "surat", E[5]); s.tag("KENYATAAN", SRC, y=306); z = s.head("MENURUT ASYRAF", wa("Asyraf") - .2, 76, 414, 128); swap(s, wa("tujuh") - .14, z); a = s.head("7 MENTERI", wa("tujuh"), 76, 414, 128); b = s.box("5 TIMBALAN MENTERI", wa("lima"), 76, 560, 96)
for k in range(7): s.cue("paper", s.at(22.34 + k * .07), .6)
for k in range(5): s.cue("paper", s.at(23.38 + k * .08), .6)
swap(s, wa("menyerahkan") - .1, a, b); s.head("SURAT RASMI", wa("menyerahkan"), 76, 414, 140); s.box("SUDAH DISERAH", wa("rasmi"), 76, 570, 116, hit=True); s.cue("impact", s.at(26.3), .7); s.cue("whoosh", s.at(27.0), .6)
# 7. the constitution, as he reads it
s = f.scene("buku", E[5], "push-up"); shot(s, "buku", E[6]); s.tag("KENYATAAN", SRC, y=306); s.head("PETIK PERLEMBAGAAN", wa("memetik"), 76, 418, 110); s.pill("PERKARA 43(5) DAN 43A(3)", wa("bagi"), 76, 570, "w", size=38); s.cue("stamp", s.at(29.34), 1); s.cue("paper", s.at(30.4), 1.6); s.cue("tick", s.at(31.4), 1)
# 8. may not stay
s = f.scene("kerusi", E[6], "push-left"); shot(s, "kerusi", E[7]); s.tag("KENYATAAN", "PENDIRIAN UMNO, 24 DIS 2026", y=306); s.head("TIDAK LAGI BOLEH", wa("tidak"), 76, 418, 128); s.box("KEKAL", s.at(33.92), 76, 568, 150, mode="slam"); s.cue("stamp", s.at(33.94), 1.2)
# 9. breath
s = f.scene("menarik", E[7], "cut"); s.flat(glow=True); s.head("TAPI YANG LEBIH", s.at(35.66), 0, 700, 130, align="c"); s.box("MENARIK…", wa("menarik"), 0, 860, 220, align="c", mode="slam")
# 10. across the House
s = f.scene("blok", E[8], "cut"); shot(s, "blok", E[9]); s.tag("KENYATAAN", SRC, y=306); s.head("UMNO KINI", wa("UMNO"), 76, 414, 140); s.box("BLOK PEMBANGKANG", s.at(39.66), 76, 570, 118, mode="slam"); s.cue("whoosh", s.at(39.1), .9); s.cue("stamp", s.at(39.70), 1.3)
# 11. talks
s = f.scene("runding", E[9], "push-left"); shot(s, "runding", E[10]); s.head("AKAN BERUNDING", wa("akan"), 76, 318, 140); s.box("PARTI PEMBANGKANG LAIN", wa("bersama"), 76, 486, 88); s.cue("impact", s.at(41.62), .7); s.cue("impact", s.at(42.56), .5); s.cue("impact", s.at(42.96), .5)
# 12. 9 January
s = f.scene("tarikh", E[10], "push-up"); shot(s, "tarikh", E[11]); s.head("PERHIMPUNAN AGUNG", wa("Perhimpunan"), 76, 318, 114); s.head("UMNO KHAS", wa("UMNO"), 76, 462, 122); s.box("9 JANUARI", s.at(47.02), 76, 606, 130, mode="slam"); s.cue("stamp", s.at(47.04), 1.1)
for t in (45.72, 46.02, 46.32, 46.62): s.cue("paper", s.at(t + .05), 1.2)
# 13. if he goes on
s = f.scene("kekal", E[11], "push-left"); shot(s, "kekal", E[12]); s.head("KALAU JOHARI", wa("kalau"), 76, 318, 150); s.box("TERUS JADI MENTERI", wa("meneruskan"), 76, 494, 114, hit=True)
# 14. the question
s = f.scene("soal", E[12], "dip"); shot(s, "soal", END); s.head("APA TINDAKAN", s.at(52.50), 76, 300, 150); s.box("UMNO?", s.at(53.06), 76, 470, 200, mode="slam"); s.cue("stamp", s.at(53.08), 1.3); s.pill("TERHADAP NAIB PRESIDEN SENDIRI", wa("Naib"), 76, 734, "w", size=36); s.cue("impact", s.at(54.04), .9); s.pill("KAU RASA APA? KOMEN", s.at(55.4), 0, 1726, "w", "c", 40)
f.write()
