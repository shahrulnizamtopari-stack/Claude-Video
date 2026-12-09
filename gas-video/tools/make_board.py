#!/usr/bin/env python3
"""Labelled storyboard contact sheet from boards/stills (made by tools/stills.cjs)."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "boards")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SEGS = [  # title, range, still time
 ("Dapur malam, gas di lantai", "0–2.6s", 1.5), ("Tangan nak tekan suis", "2.6–7.2s", 5.9), ("Dapur terlipat, bongkar", "7.2–8.8s", 8.0),
 ("Tong, regulator, hos", "8.8–12.4s", 11.8), ("Belah tong: cecair LPG", "12.4–16.4s", 15.2), ("Gas ke dapur, api biru", "16.4–20.4s", 19.2),
 ("Masalah kat hos", "20.4–22.4s", 21.6), ("Hos baru vs lama", "22.4–27s", 25.6), ("Retak dari dalam", "27–30.6s", 29.5),
 ("Gas bocor ikut retak", "30.6–33.6s", 32.4), ("Bocor kat klip hos", "33.6–36.6s", 35.8), ("Merayap kat lantai", "36.6–40.2s", 39.4),
 ("Bau ditambah", "40.2–43.4s", 42.0), ("Meter: 2% boleh meletup", "43.4–47.6s", 46.4), ("Dapur penuh gas", "47.6–50.2s", 49.6),
 ("Tekan suis", "50.2–52.2s", 51.4), ("Suis dibelah: percikan", "52.2–54.9s", 54.2), ("Api!", "54.9–56.5s", 55.9),
 ("Rewind", "56.5–58.2s", 57.3), ("Tip 1: jangan sentuh suis", "58.2–60.6s", 59.6), ("Tip 2: tutup regulator", "60.6–62.6s", 61.4),
 ("Tip 3: buka pintu, keluar", "62.6–65s", 64.2), ("Tip 4: air sabun", "65–68s", 67.0), ("Tip 5: tukar hos", "68–70.4s", 69.4),
 ("Soalan komen", "70.4–73.6s", 72.2), ("End card #2", "73.6–77s", 75.4),
]
W, H, PAD, LBL, cols = 360, 640, 14, 76, 7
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
