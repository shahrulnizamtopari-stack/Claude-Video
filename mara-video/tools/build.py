#!/usr/bin/env python3
"""Asyraf Wajdi, the MARA scholarship question (24 Dis 2026). Label Merah + 3D set (three/scene.html -> assets/clips). Red = claims and suits, blue = facts and answers.
The child is a plain grey pawn: no name, no face, no exam result. The claim is always tagged as unverified. Facts: research/mara-asyraf-2026.md"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lm import *
END = 39.4; f = Film("ISU BIASISWA MARA", END, "24 DISEMBER 2026", transcript="assets/transcript.json", vo_len=37.12); w = f.word
def wa(x):
    """First time a word is spoken inside the current scene s."""
    n = 1
    while w(x, n) < s.start - .1: n += 1
    return s.at(w(x, n))
def shot(s, name, end):
    i = s.nid("vid"); s.back.append(f'<video id="{i}" class="clip" src="assets/clips/{name}.mp4" muted playsinline data-start="0" data-duration="{round(min(end + .3, END) - s.start, 2)}" data-track-index="0" data-layout-ignore style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover"></video>')
def swap(s, t, *ids):
    for i in ids: s.out(i, t, 3 * F)
E = [4.10, 8.14, 13.30, 20.60, 23.25, 28.15, 31.05, 34.20]
# 1. hook: his own words, then the suit
s = f.scene("saman", 0); shot(s, "saman", E[0]); a = s.head("“INI SUDAH", 0, 76, 300, 150); s.js.clear(); b = s.box("MELAMPAU!”", .46, 76, 482, 180, mode="slam"); swap(s, 1.34, a, b)
s.head("ASYRAF WAJDI", wa("Asyraf"), 76, 300, 150); s.box("NAK SAMAN", 2.38, 76, 474, 150, mode="slam"); s.pill("AKAUN MEDIA SOSIAL", wa("media") - .1, 76, 672, "w", size=36); s.cue("stamp", 2.42, 1.2); s.cue("paper", 2.86, 1.2); s.cue("paper", 3.16, 1.2)
# 2. what he says
s = f.scene("fitnah", E[0], "push-up"); shot(s, "fitnah", E[1]); s.tag("KENYATAAN", "ASYRAF WAJDI, 23 DIS 2026", y=306); a = s.head("PUNCANYA?", wa("Puncanya"), 76, 418, 160); swap(s, wa("banyak") - .06, a)
s.head("BANYAK FITNAH", wa("banyak"), 76, 410, 124); s.box("TERMASUK TERHADAP ANAK", wa("termasuk"), 76, 556, 82); s.cue("impact", s.at(7.5), .8)
for k in range(6): s.cue("tick", s.at(5.2 + k * .17), 1.2)
# 3. the question that went viral
s = f.scene("soalan", E[1], "push-left"); shot(s, "soalan", E[2]); a = s.pill("MASA YANG SAMA", wa("masa"), 76, 318, "r", size=40); b = s.head("SATU SOALAN TULAR", wa("tular"), 76, 410, 124); c = s.box("BIASISWA MARA", wa("biasiswa"), 76, 556, 124, hit=True); swap(s, wa("layak") - .06, a, b, c)
s.tag("DAKWAAN", "SOALAN NETIZEN DI THREADS, BELUM DISAHKAN", wa("layak"), y=306); s.head("LAYAK KE ANAKNYA", wa("layak") + .04, 76, 418, 124); s.box("TERIMA?", wa("terima"), 76, 566, 130, hit=True)
# 4. why it matters
s = f.scene("pengerusi", E[2], "push-up"); shot(s, "pengerusi", E[3]); a = s.head("KENAPA PANAS?", wa("kenapa"), 76, 330, 150); swap(s, wa("sebab") - .06, a); s.tag("FAKTA", "FMT DAN SINAR HARIAN, 23 DIS 2026", wa("sebab"), y=306)
a = s.head("PENGERUSI MARA", wa("Pengerusi"), 76, 418, 136); b = s.box("SEJAK 2023", wa("sejak"), 76, 582, 136, hit=True); s.cue("impact", s.at(14.86), .7); swap(s, wa("letak") - .08, a, b)
s.head("LETAK JAWATAN", wa("letak"), 76, 418, 140); s.box("ISNIN, 21 DISEMBER", wa("Isnin"), 76, 586, 110, hit=True)
# 5. not verified
s = f.scene("ingat", E[3], "cut"); shot(s, "ingat", E[4]); s.head("TAPI INGAT", wa("tapi"), 76, 318, 180); s.box("BELUM DISAHKAN", s.at(22.28), 76, 530, 134, mode="slam"); s.cue("stamp", s.at(22.3), 1.3)
# 6. two questions
s = f.scene("tanya", E[4], "push-left"); shot(s, "tanya", E[5]); a = s.head("ADA YANG MASIH", wa("ada"), 76, 318, 132); b = s.head("MENUNGGU", wa("menunggu"), 76, 474, 132); c = s.box("PENJELASAN", wa("penjelasan"), 76, 636, 120); swap(s, wa("apa") - .1, a, b, c)
s.head("DUA SOALAN", wa("apa"), 76, 340, 190); s.pill("DITANYA PENGGUNA THREADS", s.at(27.5), 76, 572, "w", size=36); s.cue("stamp", s.at(26.08), .9); s.cue("stamp", s.at(27.04), .9)
# 7. leave the child out of it
s = f.scene("anak", E[5], "push-up"); shot(s, "anak", E[6]); s.tag("KOMENTAR", y=306); s.head("ANAK TAK PATUT", wa("anak"), 76, 390, 142); s.box("DIHUKUM", wa("dihukum"), 76, 562, 180, mode="slam"); s.pill("DI MEDIA SOSIAL", s.at(30.0), 76, 790, "w", size=36)
# 8. public money
s = f.scene("dana", E[6], "push-left"); shot(s, "dana", E[7]); s.tag("KOMENTAR", y=306); s.head("SOALAN DANA MARA", wa("soalan"), 76, 390, 126); s.box("PATUT DIJAWAB", wa("patut"), 76, 548, 144, mode="slam")
for k in range(9): s.cue("tick", s.at(31.2 + k * .12), 1)
s.cue("impact", s.at(32.38), .8)
# 9. which one first
s = f.scene("neraca", E[7], "dip"); shot(s, "neraca", END); s.head("SAMAN DULU?", s.at(35.16), 76, 318, 160); s.box("ATAU JELASKAN DULU?", s.at(36.14), 76, 508, 104); s.cue("stamp", s.at(35.18), 1); s.cue("stamp", s.at(36.16), 1); s.pill("KAU RASA? KOMEN DENGAN BERADAB", s.at(37.5), 0, 1500, "w", "c", 34)
f.write()
