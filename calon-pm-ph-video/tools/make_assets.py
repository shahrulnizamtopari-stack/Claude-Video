#!/usr/bin/env python3
"""Derived stills: silhouettes (-sil) and grayscale (-gray) from the cutouts."""
import os
from PIL import Image, ImageOps
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PH = os.path.join(ROOT, "assets", "photos")
for k in ["amirudin", "akmal", "matsabu", "loke", "nurul"]:
    im = Image.open(os.path.join(PH, f"{k}-cut.png")).convert("RGBA")
    a = im.getchannel("A")
    sil = Image.new("RGBA", im.size, (6, 8, 20, 255)); sil.putalpha(a)
    sil.save(os.path.join(PH, f"{k}-sil.png"))
print("ok")
