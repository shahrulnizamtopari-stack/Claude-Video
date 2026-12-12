# Sentinel-2 cloudless 2016 (EOX, CC BY 4.0) tiles -> equirectangular patch for globe.js `patches`
# python3 tools/fetch_s2.py name z lon0 lon1 lat0 lat1 outW
import sys, math, io, os, urllib.request, subprocess
from PIL import Image
name, z = sys.argv[1], int(sys.argv[2]); lon0, lon1, lat0, lat1 = map(float, sys.argv[3:7]); OW = int(sys.argv[7])
URL = "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg"
n = 2 ** z
tx = lambda lon: (lon + 180) / 360 * n
ty = lambda lat: (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
x0, x1, y0, y1 = int(tx(lon0)), int(tx(lon1)), int(ty(lat1)), int(ty(lat0))
cache = f"/tmp/claude-0/s/564774298191/scratchpad/s2cache"; os.makedirs(cache, exist_ok=True)
M = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256))
for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
        f = f"{cache}/{z}_{y}_{x}.jpg"
        if not os.path.exists(f): subprocess.run(["curl", "-s", "-o", f, URL.format(z=z, y=y, x=x)], check=True)
        M.paste(Image.open(f).convert("RGB"), ((x - x0) * 256, (y - y0) * 256))
OH = round(OW * (lat1 - lat0) / (lon1 - lon0))
out = Image.new("RGB", (OW, OH))
mp = M.load(); op = out.load()
# reproject mercator mosaic -> equirect rows (columns are linear in both)
for j in range(OH):
    lat = lat1 - (j + 0.5) / OH * (lat1 - lat0); py = (ty(lat) - y0) * 256
    row = M.crop((0, int(py), M.width, int(py) + 1))
    sx = (tx(lon0) - x0) * 256; ex = (tx(lon1) - x0) * 256
    out.paste(row.crop((int(sx), 0, int(ex), 1)).resize((OW, 1), Image.BILINEAR), (0, j))
out.save(f"assets/tex/{name}.jpg", quality=88); print(name, out.size, (x1-x0+1)*(y1-y0+1), "tiles")
