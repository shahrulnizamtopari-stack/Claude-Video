#!/usr/bin/env python3
"""Sentinel-2 cloudless 2016 (EOX, CC BY 4.0) crops -> equirectangular patches for assets/globe.js."""
import io, math, os, sys, urllib.request, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def get(z, x, y):
    for k in range(4):
        try:
            r = urllib.request.Request(f"https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg", headers={"User-Agent": "map-fetch/1.0"})
            return x, y, Image.open(io.BytesIO(urllib.request.urlopen(r, timeout=20).read())).convert("RGB")
        except Exception as e: err = e; time.sleep(1 + k)
    raise err
def crop(name, z, lo0, lo1, la0, la1, W):
    n = 2 ** z; fx = lambda lo: (lo + 180) / 360 * n; fy = lambda la: (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
    xs = range(int(fx(lo0)), int(fx(lo1)) + 1); ys = range(int(fy(la1)), int(fy(la0)) + 1)
    m = Image.new("RGB", (len(xs) * 256, len(ys) * 256))
    with ThreadPoolExecutor(6) as ex:
        for x, y, im in ex.map(lambda a: get(z, *a), [(x, y) for x in xs for y in ys]): m.paste(im, ((x - xs[0]) * 256, (y - ys[0]) * 256))
    H = round(W * (la1 - la0) / (lo1 - lo0)); a = np.asarray(m)
    X = ((np.array([fx(lo0 + (i + .5) / W * (lo1 - lo0)) for i in range(W)]) - xs[0]) * 256).astype(int)
    Y = ((np.array([fy(la1 - (j + .5) / H * (la1 - la0)) for j in range(H)]) - ys[0]) * 256).astype(int)
    im = Image.fromarray(a[Y.clip(0, a.shape[0] - 1)][:, X.clip(0, a.shape[1] - 1)]); im.save(f"{ROOT}/assets/tex/{name}.jpg", quality=90); print(name, im.size, len(xs) * len(ys), "tiles")
crop("tganu", 11, 102.2, 103.8, 3.9, 6.1, 2048)
crop("kt", 13, 102.86, 103.34, 4.95, 5.5, 2800)
