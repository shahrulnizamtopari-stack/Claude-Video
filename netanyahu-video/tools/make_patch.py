#!/usr/bin/env python3
"""Sentinel-2 cloudless (EOX, 2016 layer, CC BY 4.0) web-mercator tiles -> equirectangular patch.
usage: make_patch.py lon0 lon1 lat0 lat1 zoom out.jpg"""
import sys, math, io, os, time, urllib.request, numpy as np
from PIL import Image
lon0, lon1, lat0, lat1, z = map(float, sys.argv[1:6]); z = int(z); out = sys.argv[6]
n = 2 ** z
tx = lambda lo: (lo + 180) / 360 * n
ty = lambda la: (1 - math.log(math.tan(math.radians(la)) + 1 / math.cos(math.radians(la))) / math.pi) / 2 * n
x0, x1 = int(tx(lon0)), int(tx(lon1)); y0, y1 = int(ty(lat1)), int(ty(lat0))
M = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256))
for x in range(x0, x1 + 1):
    for y in range(y0, y1 + 1):
        url = f"https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg"
        for k in range(4):
            try: M.paste(Image.open(io.BytesIO(urllib.request.urlopen(url, timeout=30).read())).convert("RGB"), ((x - x0) * 256, (y - y0) * 256)); break
            except Exception as e: time.sleep(2 * (k + 1))
        else: print("FAILED", url)
A = np.asarray(M)
ppd = n * 256 / 360; Wd = int((lon1 - lon0) * ppd); Hd = int((lat1 - lat0) * ppd)
lons = lon0 + (np.arange(Wd) + 0.5) / ppd; lats = lat1 - (np.arange(Hd) + 0.5) / ppd
px = ((np.array([tx(l) for l in lons]) - x0) * 256).astype(int)
py = ((np.array([ty(l) for l in lats]) - y0) * 256).astype(int)
Image.fromarray(A[py[:, None], px[None, :]]).save(out, quality=90)
print(out, Wd, Hd)
