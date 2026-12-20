"""Download Esri World Imagery tiles and build equirectangular mosaics (lon/lat linear) for the map planes.
python3 tools/fetch_sat.py [name ...]   -> assets/sat/<name>.jpg + assets/sat/patches.json
Imagery: Esri, Maxar, Earthstar Geographics (credit shown in the film)."""
import json, math, os, sys, io, concurrent.futures as cf, urllib.request
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.environ.get("TILE_CACHE", "/tmp/claude-0/s/706961141123/scratchpad/tilecache")
URL = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
# name, lon0, lon1, lat0, lat1, zoom, render order
PATCHES = [
    ("base", 90.0, 128.0, -18.0, 14.0, 7, 1),
    ("semenanjung", 99.5, 105.0, 0.5, 7.0, 9, 2),
    ("jawa-bali", 110.5, 117.5, -10.0, -5.5, 9, 2),
    ("kl-johor", 101.1, 103.5, 1.9, 3.6, 11, 3),
    ("klang", 101.30, 102.05, 2.70, 3.35, 12, 4),
    ("segamat-labis", 102.55, 103.25, 2.15, 2.75, 12, 4),
    ("bali", 114.35, 115.85, -9.0, -7.95, 11, 4),
    ("kinrara-kajang", 101.56, 101.90, 2.93, 3.10, 14, 5),
    ("segamat", 102.75, 102.91, 2.44, 2.60, 14, 5),
    ("labis", 102.95, 103.09, 2.31, 2.46, 14, 5),
    ("ubud", 115.17, 115.35, -8.62, -8.42, 14, 5),
]
def tx(lon, z): return (lon + 180) / 360 * 2 ** z
def ty(lat, z): r = math.radians(lat); return (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2 ** z
def tile(z, x, y):
    p = f"{CACHE}/{z}/{x}/{y}.jpg"
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        req = urllib.request.Request(URL.format(z=z, x=x, y=y), headers={"User-Agent": "video-map-builder"})
        for a in range(4):
            try:
                data = urllib.request.urlopen(req, timeout=30).read(); break
            except Exception as e:
                if a == 3: raise
        open(p, "wb").write(data)
    return p
def build(name, lon0, lon1, lat0, lat1, z, order):
    x0, x1 = int(tx(lon0, z)), int(tx(lon1, z)); y0, y1 = int(ty(lat1, z)), int(ty(lat0, z))
    jobs = [(z, x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
    with cf.ThreadPoolExecutor(8) as ex: paths = list(ex.map(lambda j: tile(*j), jobs))
    mos = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256))
    for (zz, x, y), p in zip(jobs, paths):
        try: mos.paste(Image.open(p).convert("RGB"), ((x - x0) * 256, (y - y0) * 256))
        except Exception: pass
    ppd = 256 * 2 ** z / 360
    W, H = round((lon1 - lon0) * ppd), round((lat1 - lat0) * ppd)
    sx0 = (tx(lon0, z) - x0) * 256
    crop = mos.crop((int(sx0), 0, int(sx0) + W, mos.height))
    out = Image.new("RGB", (W, H))
    for row in range(H):  # mercator -> equirect, row by row
        lat = lat1 - (row + 0.5) / ppd
        sy = int((ty(lat, z) - y0) * 256)
        out.paste(crop.crop((0, sy, W, sy + 1)), (0, row))
    out.save(f"{ROOT}/assets/sat/{name}.jpg", quality=86)
    print(name, W, H, len(jobs), "tiles", flush=True)
    return {"name": name, "lon0": lon0, "lon1": lon1, "lat0": lat0, "lat1": lat1, "order": order}
if __name__ == "__main__":
    want = sys.argv[1:]
    meta = [build(*p) if (not want or p[0] in want) else {"name": p[0], "lon0": p[1], "lon1": p[2], "lat0": p[3], "lat1": p[4], "order": p[6]} for p in PATCHES]
    json.dump(meta, open(f"{ROOT}/assets/sat/patches.json", "w"), indent=1)
