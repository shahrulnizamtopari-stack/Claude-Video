import sys, glob, os; from PIL import Image
d, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4; f = sorted(glob.glob(d + "/s_*.jpg"), key=lambda p: float(p.split("_")[-1][:-4]))
c = Image.new("RGB", (n * 405, ((len(f) + n - 1) // n) * 720))
for i, p in enumerate(f): c.paste(Image.open(p).convert("RGB").resize((405, 720)), (i % n * 405, i // n * 720))
c.save(d + "/sheet.jpg")
