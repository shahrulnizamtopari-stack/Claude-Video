#!/usr/bin/env python3
"""LABEL MERAH demo reel: an INVENTED story (a chicken blamed for the price of nasi lemak) that shows every component.
Copy this folder for a new film, then replace the story below. With a voiceover, pass transcript= and vo_len= to Film and
write sc.at(film.word("resit")) instead of plain seconds."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lm import *

film = Film(topic="CONTOH · KES NASI LEMAK", total=33.4, brand="LABEL MERAH")
IC_UP = '<path d="M3 17l6-6 4 4 8-9"/><path d="M15 6h6v6"/>'
IC_ANGRY = '<circle cx="12" cy="12" r="9"/><path d="M8 16c2-2.6 6-2.6 8 0M7.5 8.5l3 1.6M16.5 8.5l-3 1.6"/>'
IC_TARGET = '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2"/>'

# 01 hook title
s = film.scene("hook", 0)
s.plate("pasar.jpg"); s.kicker("Siasatan · isu nasi lemak", .15, y=560)
s.head("Ayam kena", .45, y=620, size=190); s.box("tuduh lagi", 1.05, y=850, size=170, hit=True)

# 02 person / suspect
s = film.scene("suspek", 2.6, "push-up")
s.plate("reban.jpg"); s.kicker("Bukan salah dia", .35); s.head("Seorang", .8, size=150)
s.cutout("ayam.png", .1, 300, 610, 760, "Si Ayam", "Suspek utama harga naik", 76, 1130)

# 03 icon chain
s = film.scene("rantai", 5.2, "push-left")
s.plate("berita.jpg"); s.kicker("Macam mana cerita merebak", .1)
s.chain([(IC_UP, "Harga naik", .4), (IC_ANGRY, "Orang marah", 1.1), (IC_TARGET, "Salahkan ayam", 1.9)])

# 04 timeline
s = film.scene("masa", 8.4, "cut")
s.plate("kertas.jpg"); s.timeline([("2024", "RM2.00 sebungkus", .35), ("2026", "RM3.50 sebungkus", 1.15)])
s.numlist([("Santan naik", 2.0), ("Sewa gerai naik", 2.6), ("Gas naik", 3.2)], y=1010)

# 05 news cards + question
s = film.scene("berita", 12.6, "push-left")
s.plate("berita.jpg"); s.kicker("Tapi kenapa...", .1)
s.cards([dict(x=76, y=430, w=700, t=.3, brand="Berita Contoh", title="Harga nasi lemak naik,<br>ayam dipersalahkan", meta="Kad rekaan untuk demo"),
         dict(x=300, y=700, w=704, t=1.0, brand="Akhbar Rekaan", bar="#7A1A12", title="Peniaga: tengok dulu<br>resit santan", meta="Kad rekaan untuk demo", under=1.5, line=(30, 199, 262))])
s.head("Semua tunjuk ayam?", 2.0, y=1120, size=100)

# 06 scales
s = film.scene("timbang", 15.9, "cut")
s.flat(); s.kicker("Dalam cerita ni", .05); s.scales("LABEL", "FAKTA", .1, .75)
s.head("Label", 1.0, y=1080, size=130, color=RED); s.head("lebih berat", 1.35, x=410, y=1080, size=130)

# 07 document + highlighter, FAKTA tag
s = film.scene("resit", 18.4, "dip")
s.plate("resit.jpg"); s.tag("FAKTA", "Resit contoh, data rekaan")
s.document(["Santan sekotak: naik 40 sen.", "Sewa gerai: naik 45 sen.", "Gas dan plastik: naik 25 sen.", "Ayam seketul: naik 40 sen."], [(0, .9), (1, 1.25), (2, 1.6)], .35, title="PECAHAN KOS SEBUNGKUS", y=480, size=48)
s.head('Bukan ayam <span style="color:%s">seekor</span>' % RED, 2.2, y=1010, size=112)

# 08 arc with counters
s = film.scene("kira", 21.6, "dip")
s.plate("resit.jpg"); s.tag("FAKTA", "Data rekaan · 150 sen kenaikan"); s.arc([(110, RED, "Sen · kos lain", .35), (40, "#6E8FD8", "Sen · ayam", 1.15)], 150, .15, y=440)
s.pill("Ayam cuma 40 daripada 150 sen", 1.9, 0, 1290, "w", "c", 36)

# 09 equation struck out
s = film.scene("sama", 24.5, "cut")
s.flat(); s.kicker("Kami tak kata begini", .05); s.equation("Ayam", "punca", .2, .9, y=560, size=150)
s.head("Kami tunjuk resit", 1.5, y=850, size=120, align="c")

# 10 checklist + stamp
s = film.scene("semak", 27.0, "push-up")
s.plate("kertas.jpg"); s.tag("DAKWAAN PEMBELI", "Watak rekaan"); s.head("Ayam punca semua", .3, y=456, size=110)
s.checklist([(False, "Semak harga santan", .7), (False, "Semak sewa gerai", 1.1), (True, "Marah ayam dulu", 1.5)], y=640); s.stamp("Tak adil", 2.15, 520, 1090, 120)

# 11 verdict
s = film.scene("akhir", 30.4, "cut")
s.flat(glow=True); film.riser(30.4)
s.head("Ayam bukan", .1, y=600, size=180, align="c", mode="slam"); s.box("musuh kita", .75, y=830, size=170, align="c", mode="slam")
s.motto("Baca resit dulu", 1.7, y=1130)

film.write()
