#!/usr/bin/env python3
"""Stitch Esri World Imagery tiles into a 1080x1920 still and print pixel positions of named points.
usage: make_map.py out.jpg zoom scale lat,lng(center) name=lat,lng ...
The tiles are rendered at `zoom` and scaled by `scale` (e.g. 0.56 gives an effective zoom of about zoom-0.84)."""
import io, math, sys, urllib.request
from PIL import Image
out, z, scale, center = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
W, H = 1080, 1920
def px(lat, lng):
    n = 256 * 2 ** z
    x = (lng + 180) / 360 * n
    s = math.sin(math.radians(lat)); y = (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n
    return x, y
clat, clng = map(float, center.split(","))
cx, cy = px(clat, clng)
rw, rh = W / scale, H / scale
x0, y0 = cx - rw / 2, cy - rh / 2
canvas = Image.new("RGB", (math.ceil(rw), math.ceil(rh)))
for ty in range(int(y0 // 256), int((y0 + rh) // 256) + 1):
    for tx in range(int(x0 // 256), int((x0 + rw) // 256) + 1):
        url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty}/{tx}"
        tile = Image.open(io.BytesIO(urllib.request.urlopen(url, timeout=30).read())).convert("RGB")
        canvas.paste(tile, (round(tx * 256 - x0), round(ty * 256 - y0)))
canvas.resize((W, H), Image.LANCZOS).save(out, quality=88)
for p in sys.argv[5:]:
    name, ll = p.split("="); lat, lng = map(float, ll.split(","))
    x, y = px(lat, lng); print(name, round((x - x0) * scale), round((y - y0) * scale))
