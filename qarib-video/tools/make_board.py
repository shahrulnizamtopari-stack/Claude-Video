#!/usr/bin/env python3
"""Labelled storyboard contact sheet from boards/stills (made by tools/stills.cjs)."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "boards")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SEGS = [  # title, range, still time
 ("Hook: doa, sejuk", "0–3s", 1.8), ("Bila orang tanya Nabi…", "3–8s", 7.2), ("3 soalan dicop QUL", "8–12s", 11.9),
 ("Tanya tentang Allah", "12–14s", 13.6), ("Cop QUL tak turun", "14–16s", 14.9), ("Fa innī qarīb (pelita nyala)", "16–19s", 17.6),
 ("KATA KUNCI + korban", "19–23s", 21.0), ("Zoom: Sekarang", "23–27s", 26.3), ("Kenapa doa tak jadi?", "27–29s", 28.4),
 ("Hadis (Musnad Ahmad)", "29–35s", 31.5), ("3 jawapan doa", "35–41s", 39.5), ("Amalan malam ni", "42–47s", 44.0),
 ("Share + tamat", "47–50s", 47.5),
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
