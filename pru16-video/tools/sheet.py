"""python3 tools/sheet.py <dir> <out.jpg> [cols] [cell width]: contact sheet of stills, time under each."""
import glob, os, sys
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1:3]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 6; w = int(sys.argv[4]) if len(sys.argv) > 4 else 330
fs = sorted(glob.glob(d + "/*.jpg")); h = w * 16 // 9; rows = -(-len(fs) // cols); im = Image.new("RGB", (cols * (w + 6), rows * (h + 6)), "#333"); dr = ImageDraw.Draw(im); f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
for i, p in enumerate(fs):
    x, y = i % cols * (w + 6), i // cols * (h + 6); im.paste(Image.open(p).resize((w, h)), (x, y)); dr.text((x + 6, y + 6), os.path.basename(p)[3:-4], fill="yellow", font=f)
im.save(out, quality=88)
