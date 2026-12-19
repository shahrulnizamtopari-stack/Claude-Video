#!/usr/bin/env python3
"""Derived stills: silhouettes (-sil) from the cutouts."""
import os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PH = os.path.join(ROOT, "assets", "photos")
for k in ["azalina", "nancy", "rina", "hannah", "nurul", "wanazizah"]:
    im = Image.open(os.path.join(PH, f"{k}-cut.png")).convert("RGBA")
    sil = Image.new("RGBA", im.size, (6, 8, 20, 255)); sil.putalpha(im.getchannel("A"))
    sil.save(os.path.join(PH, f"{k}-sil.png"))
print("ok")
