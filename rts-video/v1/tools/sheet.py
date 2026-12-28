#!/usr/bin/env python3
"""python3 tools/sheet.py out.jpg columns width a.jpg b.jpg ...   puts stills side by side"""
import sys
from PIL import Image
o, c, w, *f = sys.argv[1:]; c, w = int(c), int(w); I = [Image.open(x) for x in f]; h = round(w * I[0].height / I[0].width); S = Image.new("RGB", (w * c, h * -(-len(I) // c)))
for i, x in enumerate(I): S.paste(x.resize((w, h), Image.LANCZOS), (i % c * w, i // c * h))
S.save(o, quality=92)
