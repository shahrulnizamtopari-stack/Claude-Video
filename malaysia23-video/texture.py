"""texture.py - relief texture (colour, hillshade, clouds), cached as cache/tex.npz."""
import os
import numpy as np, cv2
import geo

rng = np.random.default_rng(7)

def fbm(h, w, base=6, octaves=7, persist=0.55, seed=0):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        gh, gw = max(2, int(base * 2 ** o * h / max(h, w))) + 1, max(2, int(base * 2 ** o * w / max(h, w))) + 1
        g = r.random((gh, gw), dtype=np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp; amp *= persist
    return out / tot

# real mountain ranges (lon, lat polylines) with height and width (km)
RANGES = [
    ([(115.75, 5.0), (116.2, 5.6), (116.55, 6.08), (116.9, 6.6)], 1.0, 35),    # Crocker + Kinabalu
    ([(114.2, 1.2), (114.9, 2.2), (115.3, 3.2), (115.6, 4.1), (116.1, 4.6)], 0.75, 55),  # Iran / Kelabit highlands
    ([(113.0, 0.6), (114.2, 1.0), (115.0, 1.2)], 0.6, 45),                     # Muller
    ([(110.8, -0.7), (112.2, -0.6), (113.4, -0.3)], 0.55, 45),                 # Schwaner
    ([(116.6, 4.2), (117.4, 4.9), (118.0, 5.3)], 0.45, 35),                    # interior Sabah
    ([(117.6, 8.6), (118.5, 9.5), (119.4, 10.6)], 0.45, 18),                   # Palawan spine
    ([(120.8, 15.8), (120.95, 17.0), (121.0, 18.2)], 0.85, 30),                # Cordillera
    ([(121.4, 14.8), (121.7, 16.3), (122.1, 17.8)], 0.6, 22),                  # Sierra Madre
    ([(101.3, 6.2), (101.7, 4.6), (102.0, 3.2)], 0.6, 35),                     # Titiwangsa
    ([(98.6, 2.6), (100.2, 0.3), (101.8, -1.6), (103.3, -3.4)], 0.75, 35),     # Barisan
    ([(123.0, 7.8), (124.2, 8.0), (125.2, 7.8)], 0.6, 40),                     # Mindanao
]

def build():
    path = os.path.join(geo.CACHE, "tex.npz")
    if os.path.exists(path):
        return dict(np.load(path))
    m = geo.build()
    H, W = geo.H, geo.W
    land = (m["land"] > 127) & ~(m["lakes"] > 127)
    land_u8 = land.astype(np.uint8)
    d_land = cv2.distanceTransform(land_u8, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) * geo.RES        # km inland
    d_sea = cv2.distanceTransform(1 - land_u8, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) * geo.RES     # km offshore

    # ---- height
    n = fbm(H, W, base=8, octaves=8, seed=1)
    det = fbm(H, W, base=90, octaves=4, seed=9)
    ridged = 1 - np.abs(fbm(H, W, base=45, octaves=6, seed=2) * 2 - 1)
    small = np.zeros((H // 4, W // 4), np.float32)
    for pts, hgt, wid in RANGES:
        px = np.array([geo.ll2px(lo, la) for lo, la in pts]) / 4
        lay = np.zeros_like(small)
        cv2.polylines(lay, [np.round(px * 8).astype(np.int32)], False, 1.0, 1, cv2.LINE_AA, shift=3)
        sig = wid / geo.RES / 4 / 2
        lay = cv2.GaussianBlur(lay, (0, 0), sig)
        lay = lay / (lay.max() + 1e-6) * hgt
        small = np.maximum(small, lay)
    rmask = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    height = 0.18 * n + 0.05 * det + rmask * (0.25 + 0.95 * ridged ** 1.5)
    coast_fade = np.clip(d_land / 45.0, 0, 1) ** 0.6
    height = height * coast_fade * land
    height = cv2.GaussianBlur(height, (0, 0), 0.8)

    # ---- hillshade (light from north-west): slopes rising to the SE face the NW light
    hp = height - cv2.GaussianBlur(height, (0, 0), 20)
    gx = (cv2.Sobel(hp, cv2.CV_32F, 1, 0, ksize=3) + 0.3 * cv2.Sobel(height, cv2.CV_32F, 1, 0, ksize=3)) / 8
    gy = (cv2.Sobel(hp, cv2.CV_32F, 0, 1, ksize=3) + 0.3 * cv2.Sobel(height, cv2.CV_32F, 0, 1, ksize=3)) / 8
    hill = np.clip(0.5 + (gx + gy) * 0.7071 * 95, 0, 1)
    hill = (hill * land + 0.5 * (~land)).astype(np.float32)

    del n, det, ridged, rmask, gx, gy, hp, coast_fade
    hill = hill.astype(np.float32)
    tone = fbm(H, W, base=10, octaves=6, seed=3)
    sn = fbm(H, W, base=12, octaves=5, seed=4)
    deep = np.array([58, 98, 36], np.float32); warm = np.array([104, 140, 58], np.float32)
    olive = np.array([142, 150, 84], np.float32); sand = np.array([214, 196, 146], np.float32)
    rock = np.array([128, 112, 92], np.float32); snow = np.array([238, 238, 240], np.float32)
    stops = [(0, (70, 210, 205)), (6, (40, 175, 198)), (35, (24, 118, 176)), (200, (16, 72, 140)), (600, (10, 40, 96))]
    lat_all = np.linspace(geo.LONLAT_BOX[3], geo.LONLAT_BOX[1], H, dtype=np.float32)
    rgb = np.zeros((H, W, 3), np.uint8)
    B = 512
    for y0 in range(0, H, B):
        y1 = min(H, y0 + B); sl = slice(y0, y1)
        lat = lat_all[sl][:, None]; tn = tone[sl]; hg = height[sl]; dl = d_land[sl]; ds = d_sea[sl]; ld = land[sl]; hl = hill[sl]
        tt = np.clip((tn - 0.35) * 2.2, 0, 1)[..., None]
        col = deep * (1 - tt) + warm * tt
        dry = (np.clip((lat - 13.0) / 6.0, 0, 1) * np.clip((tn - 0.45) * 3, 0, 1))[..., None]
        col = col * (1 - dry) + olive * dry
        beach = np.clip(1 - dl / 2.2, 0, 1)[..., None] * 0.85
        col = col * (1 - beach) + sand * beach
        hr = np.clip((hg - 0.55) / 0.35, 0, 1)[..., None]; col = col * (1 - hr) + rock * hr
        hs = np.clip((hg - 1.05) / 0.2, 0, 1)[..., None]; col = col * (1 - hs) + snow * hs
        dd = ds + (sn[sl] - 0.5) * 30
        sea = np.full(col.shape, stops[0][1], np.float32)
        for (d0, _), (d1, c1) in zip(stops[:-1], stops[1:]):
            k = np.clip((dd - d0) / (d1 - d0), 0, 1)[..., None]
            sea = sea * (1 - k) + np.array(c1, np.float32) * k
        foam = (np.clip(1 - ds / 0.9, 0, 1) * (~ld))[..., None] * 0.55
        sea = sea * (1 - foam) + np.array([235, 245, 240], np.float32) * foam
        out = np.where(ld[..., None], col * (0.68 + 0.64 * hl[..., None]), sea)
        rgb[sl] = np.clip(out, 0, 255).astype(np.uint8)
    del tone, sn

    # ---- clouds (separate layer, tileable-ish)
    cl = fbm(H // 2, W // 2, base=9, octaves=6, seed=5)
    cl = np.clip((cl - 0.56) * 5.0, 0, 1)
    cl = cv2.GaussianBlur(cl, (0, 0), 2.5)
    clouds = cv2.resize((cl * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)

    det = fbm(512, 512, base=16, octaves=4, seed=11)
    det = ((det - det.mean()) / (det.std() + 1e-6) * 40 + 128).clip(0, 255).astype(np.uint8)
    out = dict(rgb=rgb, hill=(hill * 255).astype(np.uint8), clouds=clouds, detail=det,
               dland=np.clip(d_land, 0, 255).astype(np.uint8))
    np.savez(path, **out)
    prev = cv2.resize(rgb, (W // 5, H // 5), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(geo.CACHE, "tex_preview.jpg"), prev[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
    return out

if __name__ == "__main__":
    import time; t = time.time(); build(); print("tex built", round(time.time() - t, 1), "s")
