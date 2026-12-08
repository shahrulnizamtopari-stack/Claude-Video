#!/usr/bin/env python3
"""Labelled storyboard contact sheet from boards/stills (made by tools/stills.cjs)."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "boards")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SEGS = [  # title, range, still time
 ("Bilik malam", "0–3.4s", 0.5), ("Tersorok belakang sofa", "3.4–6.8s", 5.0), ("Bilik terurai, bongkar", "6.8–8.4s", 7.9),
 ("Tiga jalur logam", "8.4–12.2s", 11.4), ("Kongsi satu wayar", "12.2–15.6s", 14.2), ("Had 3,000W", "15.6–19.4s", 18.0),
 ("Tangan cucuk cerek", "19.4–23s", 19.6), ("+ seterika: lebih had", "23–26.4s", 25.4), ("Belah wayar", "26.4–28.8s", 28.4),
 ("Ori vs murah", "28.8–33.2s", 32.0), ("Tembaga nipis panas", "33.2–36.8s", 36.0), ("Tangan sambung lapis 2", "36.8–39.6s", 38.2),
 ("Tiga lapis, semua penuh", "39.6–42.4s", 42.0), ("Wayar pertama paling panas", "42.4–45s", 44.2), ("Cair, hangus, percikan", "45–47.6s", 46.8),
 ("...api!", "47.6–49.4s", 48.9), ("Bilik terbina semula", "49.4–52.6s", 51.4), ("Langsir terbakar", "52.6–55.4s", 54.6),
 ("Rewind", "55.4–57.2s", 56.0), ("Tip 1: tangan cabut", "57.2–59.4s", 58.0), ("Tip 2: label ST-SIRIM", "59.4–61.2s", 60.4),
 ("Tip 3: plug panas? cabut", "61.2–63s", 62.0), ("Soalan komen", "63–67.6s", 65.5), ("End card", "67.6–71s", 69.0),
]
W, H, PAD, LBL, cols = 360, 640, 14, 76, 6
rows = (len(SEGS) + cols - 1) // cols
sheet = Image.new("RGB", (cols * W + (cols + 1) * PAD, rows * (H + LBL) + (rows + 1) * PAD), (18, 18, 22))
d = ImageDraw.Draw(sheet); fb, fr = ImageFont.truetype(FB, 21), ImageFont.truetype(FR, 18)
for i, (title, rng, t) in enumerate(SEGS):
    x = PAD + (i % cols) * (W + PAD); y = PAD + (i // cols) * (H + LBL + PAD)
    im = Image.open(os.path.join(B, "stills", f"t{t:05.2f}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
    sheet.paste(im, (x, y + LBL))
    d.text((x, y + 8), f"{i+1}. {title}", font=fb, fill=(255, 255, 255))
    d.text((x, y + 40), f"{rng}  ·  still {t}s", font=fr, fill=(255, 150, 70))
sheet.save(os.path.join(B, "contact-sheet.jpg"), quality=88); print("ok", sheet.size)
