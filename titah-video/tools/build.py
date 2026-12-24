#!/usr/bin/env python3
"""Titah kekal (24 Dis 2026), sequel to surat-video. Label Merah + 3D sets (three/scene.html -> assets/clips). Red light = party, gold light = titah. Facts: research/surat-bn-2026.md"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lm import *
END = 41.2; f = Film("KABINET MALAYSIA", END, "24 DISEMBER 2026", transcript="assets/transcript.json", vo_len=38.96); w = f.word
def wa(x):
    """First time a word is spoken inside the current scene s."""
    n = 1
    while w(x, n) < s.start - .1: n += 1
    return s.at(w(x, n))
def shot(s, name, end):
    i = s.nid("vid"); s.back.append(f'<video id="{i}" class="clip" src="assets/clips/{name}.mp4" muted playsinline data-start="0" data-duration="{round(min(end + .3, END) - s.start, 2)}" data-track-index="0" data-layout-ignore style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover"></video>')
def swap(s, t, *ids):
    for i in ids: s.out(i, t, 3 * F)
E = [2.42, 4.72, 9.68, 12.64, 17.46, 19.90, 23.48, 27.24, 29.30, 34.24, 36.84]
# 1. hook: 12 letters
s = f.scene("meja", 0); shot(s, "meja", E[0]); s.box("12 SURAT", 0, 76, 292, 166, mode="slam"); s.js.clear(); s.head("LETAK JAWATAN", wa("letak"), 76, 500, 112)  # clear(): the hook is fully there on frame 0
for k in range(11): s.cue("paper", round(.3 + k * 1.36 / 11, 3), 1)
s.cue("stamp", 1.66, 1.1)
# 2. hook: all stay
s = f.scene("kekal", E[0], "cut"); shot(s, "kekal", E[1]); s.head("AGONG TITAH", wa("Agong"), 76, 310, 160); s.box("SEMUA KEKAL!", s.at(3.98), 76, 510, 160, mode="slam"); s.cue("stamp", s.at(4.0), 1.2); f.riser(3.98)
# 3. seven and five
s = f.scene("nama", E[1], "push-up"); shot(s, "nama", E[2]); a = s.head("7 MENTERI", wa("7"), 76, 318, 170); b = s.box("5 TIMBALAN MENTERI", wa("5"), 76, 524, 108); c = s.pill("BARISAN NASIONAL", wa("Barisan"), 76, 672, "w", size=36)
for k in range(7): s.cue("paper", s.at(4.9 + k * .06), .6)
for k in range(5): s.cue("paper", s.at(5.62 + k * .07), .6)
swap(s, wa("serah") - .06, a, b, c); s.head("SURAT DISERAH", wa("serah"), 76, 330, 140); s.box("KEPADA ANWAR", wa("kepada"), 76, 502, 136); s.cue("impact", s.at(8.95), .7)
# 4. the palace speaks
s = f.scene("istana", E[2], "push-left"); s.plate("istana.jpg", 1.08); s.pill("HARI INI, 24 DISEMBER", wa("hari"), 76, 318, "r", size=40); s.head("ISTANA NEGARA", wa("Istana"), 76, 410, 154); s.box("KELUAR KENYATAAN", wa("keluarkan"), 76, 598, 118, hit=True)
i = s.nid("cr"); s.add(f'<div class="a src" id="{i}" style="left:76px;top:1500px;font-size:26px">FOTO: CEPHOTO, UWE ARANAS (CC BY-SA 3.0)</div>'); s.fade(i, .2)
# 5. the statement and the list
s = f.scene("titah", E[3], "push-up"); shot(s, "titah", E[4]); s.tag("FAKTA", "KENYATAAN ISTANA NEGARA, 24 DIS 2026", y=306); s.head("YANG DI-PERTUAN AGONG", wa("yang"), 76, 418, 92); s.head("TERIMA SENARAI NAMA", wa("menerima"), 76, 524, 92); s.box("MAHU LETAK JAWATAN", wa("mahu") - .3, 76, 640, 92); s.cue("paper", s.at(14.62), 1.6)
# 6. however
s = f.scene("namun", E[4], "cut"); s.plate("istana-gelap.jpg", 1.06); s.head("BAGAIMANAPUN", wa("Bagaimanapun"), 76, 330, 158, mode="slam")
s.cards([dict(x=60, y=680, w=960, t=wa("Seri"), img="fmt.jpg", under=wa("menitahkan"), line=(48, 266, 766)), dict(x=60, y=1096, w=960, t=wa("Baginda"), img="hm.jpg")])
# 7. every row stays
s = f.scene("semua", E[5], "push-up"); shot(s, "semua", E[6]); s.head("SEMUA MENTERI", wa("semua"), 76, 310, 140); s.head("DAN TIMBALAN MENTERI", wa("Timbalan") - .1, 76, 470, 96); s.box("KEKAL", s.at(22.1), 76, 606, 220, mode="slam"); s.cue("stamp", s.at(22.12), 1.1)
for t in (20.8, 21.1, 21.74): s.cue("impact", s.at(t), .55)
# 8. the reason
s = f.scene("gear", E[6], "push-left"); shot(s, "gear", E[7]); s.pill("TUJUANNYA", wa("Tujuannya"), 76, 318, "r", size=40); s.head("KESTABILAN POLITIK", wa("Kestabilan"), 76, 410, 122); s.head("KELANCARAN PENTADBIRAN", wa("Kelancaran"), 76, 560, 96); s.cue("impact", s.at(24.5), .6)
for k in range(8): s.cue("tick", s.at(25.6 + k * .2), .9)
# 9. the problem
s = f.scene("masalah", E[7], "cut"); s.flat(glow=True); s.head("MASALAHNYA", wa("Masalahnya"), 0, 440, 184, align="c", mode="slam")
i = s.nid("cal"); s.add(f'<div class="a paper" id="{i}" style="left:270px;top:760px;width:540px;height:600px;overflow:hidden;text-align:center"><div class="an" style="background:{RED};color:{WHITE};font-size:70px;padding:16px 0 20px">DISEMBER 2026</div><div class="an" style="font-size:330px;line-height:1.05;margin-top:-6px">21</div><div class="an" style="font-size:78px;color:{RED};line-height:1.0">ISNIN</div></div>'); s.rise(i, wa("hari") - .1, 60, 8 * F); s.cue("paper", wa("hari") - .1, 1.6)
# 10. the council said no
s = f.scene("mkt", E[8], "push-up"); shot(s, "mkt", E[9]); s.tag("FAKTA", "FMT, 21 DAN 24 DIS 2026", y=306); a = s.head("MAJLIS KERJA", wa("Majlis"), 76, 418, 136); b = s.head("TERTINGGI UMNO", wa("Tertinggi"), 76, 572, 136); swap(s, wa("sebulat") - .06, a, b)
s.head("SEBULAT SUARA", wa("sebulat"), 76, 418, 136); s.box("TOLAK SEMUA", s.at(32.40), 76, 572, 140, mode="slam"); s.cue("stamp", s.at(32.42), 1.2)
# 11. two directions
s = f.scene("arah", E[9], "push-left"); shot(s, "arah", E[10]); s.head("PARTI KATA KELUAR", wa("parti"), 76, 326, 126); s.box("TITAH KATA KEKAL", wa("titah"), 76, 492, 130); s.cue("impact", s.at(34.98), .9); s.cue("impact", s.at(36.06), 1)
# 12. the question
s = f.scene("jawapan", E[10], "dip"); shot(s, "podium", END); a = s.head("JADI SEKARANG", wa("sekarang") - .2, 76, 326, 140); s.out(a, wa("apa") - .06, 3 * F); s.head("APA JAWAPAN", wa("apa"), 76, 318, 170); s.box("UMNO?", s.at(38.4), 76, 526, 270, mode="slam"); s.cue("stamp", s.at(38.42), 1); s.pill("KAU RASA APA? KOMEN", s.at(39.4), 0, 1316, "w", "c", 40)
f.write()
