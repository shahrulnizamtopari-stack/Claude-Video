#!/usr/bin/env python3
"""Sentinel-2 cloudless 2016 (EOX, CC BY 4.0) -> equirectangular patch assets/tex/s2-swk.png
lon 109.5-112.5, lat 0.9-2.9 (Kuching to Sibu), 700 px/deg."""
import math, os, io, urllib.request, numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LON0, LON1, LAT0, LAT1, PPD, Z = 109.5, 112.5, 0.9, 2.9, 700, 10
URL = "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg"
n = 2 ** Z
tx = lambda lon: (lon + 180) / 360 * n
ty = lambda lat: (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
x0, x1 = int(tx(LON0)), int(tx(LON1)); y0, y1 = int(ty(LAT1)), int(ty(LAT0))
mos = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256))
for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
        b = urllib.request.urlopen(URL.format(z=Z, y=y, x=x), timeout=30).read()
        mos.paste(Image.open(io.BytesIO(b)).convert("RGB"), ((x - x0) * 256, (y - y0) * 256))
M = np.asarray(mos)
W, H = round((LON1 - LON0) * PPD), round((LAT1 - LAT0) * PPD)
lons = LON0 + (np.arange(W) + 0.5) / PPD; lats = LAT1 - (np.arange(H) + 0.5) / PPD
px = ((np.array([tx(l) for l in lons]) - x0) * 256).astype(int).clip(0, M.shape[1] - 1)
py = ((np.array([ty(l) for l in lats]) - y0) * 256).astype(int).clip(0, M.shape[0] - 1)
out = M[py[:, None], px[None, :]]
Image.fromarray(out).save(os.path.join(ROOT, "assets", "tex", "s2-swk.jpg"), quality=88)
print(W, H, (x1 - x0 + 1) * (y1 - y0 + 1), "tiles")
