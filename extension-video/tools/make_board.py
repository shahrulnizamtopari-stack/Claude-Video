#!/usr/bin/env python3
"""Labelled storyboard contact sheet from boards/stills (made by tools/stills.cjs)."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "boards")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SEGS = [  # title, range, still time
 ("Hook: ada kat setiap rumah", "0–3s", 1.5), ("Boleh bakar rumah", "3–6.6s", 5.2), ("Bongkar: belah", "6.6–8s", 7.6),
 ("Tiga jalur logam", "8–12s", 11.0), ("Kongsi satu wayar", "12–15.5s", 14.0), ("Had 3,000W", "15.5–19.4s", 18.0),
 ("Cucuk cerek", "19.4–23.2s", 22.0), ("+ seterika: lebih had", "23.2–26.4s", 25.5), ("Belah wayar", "26.4–29s", 28.6),
 ("Ori vs murah", "29–33.3s", 32.0), ("Tembaga nipis panas", "33.3–37s", 36.0), ("Cair, percikan", "37–39.4s", 38.9),
 ("...api", "39.4–41s", 40.1), ("Extension dalam extension", "41–45.2s", 44.0), ("3 tip selamat", "45.2–50.6s", 50.0),
 ("Soalan komen + end card", "50.6–58s", 56.5),
]
W, H, PAD, LBL, cols = 432, 768, 16, 84, 4
rows = (len(SEGS) + cols - 1) // cols
sheet = Image.new("RGB", (cols * W + (cols + 1) * PAD, rows * (H + LBL) + (rows + 1) * PAD), (18, 18, 22))
d = ImageDraw.Draw(sheet); fb, fr = ImageFont.truetype(FB, 25), ImageFont.truetype(FR, 20)
for i, (title, rng, t) in enumerate(SEGS):
    x = PAD + (i % cols) * (W + PAD); y = PAD + (i // cols) * (H + LBL + PAD)
    im = Image.open(os.path.join(B, "stills", f"t{t:05.2f}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
    sheet.paste(im, (x, y + LBL))
    d.text((x, y + 8), f"{i+1}. {title}", font=fb, fill=(255, 255, 255))
    d.text((x, y + 46), f"{rng}  ·  still {t}s", font=fr, fill=(255, 150, 70))
sheet.save(os.path.join(B, "contact-sheet.jpg"), quality=88); print("ok", sheet.size)
