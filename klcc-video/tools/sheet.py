# python3 tools/sheet.py stills_dir out.jpg [cols] [width]
import sys, glob, os
from PIL import Image
d, out = sys.argv[1:3]; c = int(sys.argv[3]) if len(sys.argv) > 3 else 5; w = int(sys.argv[4]) if len(sys.argv) > 4 else 300
f = sorted(glob.glob(os.path.join(d, "shot-*.jpg"))); h = w * 16 // 9; r = -(-len(f) // c); S = Image.new("RGB", (c * w, r * h))
for i, x in enumerate(f): S.paste(Image.open(x).resize((w, h), Image.LANCZOS), (i % c * w, i // c * h))
S.save(out, quality=88)
