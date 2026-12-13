"""texture.py - relief textures (colour, hillshade, clouds) for both levels, cached in cache/.
coarse -> cache/tex.npz, fine (Klang Valley) -> cache/tex_fine.npz (+ a city texture for 'today')."""
import os
import numpy as np, cv2
import geo

def fbm(h, w, base=6, octaves=7, persist=0.55, seed=0):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        gh, gw = max(2, int(base * 2 ** o * h / max(h, w))) + 1, max(2, int(base * 2 ** o * w / max(h, w))) + 1
        if gh > h or gw > w: break
        g = r.random((gh, gw), dtype=np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp; amp *= persist
    return out / tot

def fbm_km(lev, feature_km, octaves, seed, persist=0.55):
    ext = max(lev.W, lev.H) * lev.res
    return fbm(lev.H, lev.W, base=max(2, ext / feature_km), octaves=octaves, seed=seed, persist=persist)

# real mountain ranges (lon, lat polylines), height, width (km)
RANGES = [
    ([(101.15, 6.4), (101.35, 5.2), (101.45, 4.4), (101.72, 3.6), (101.85, 3.1), (102.05, 2.75)], 0.85, 40),   # Titiwangsa
    ([(102.1, 4.9), (102.5, 4.6), (102.9, 4.4)], 0.6, 35),                                                     # Tahan
    ([(101.0, 5.6), (100.9, 4.9), (100.95, 4.3)], 0.45, 22),                                                    # Bintang
    ([(95.3, 5.4), (97.0, 3.8), (98.6, 2.4), (100.2, 0.3), (101.8, -1.6), (103.3, -3.4), (104.6, -5.4)], 0.8, 38),  # Barisan
    ([(98.3, 19.5), (98.5, 17.0), (98.7, 15.0), (99.1, 12.0), (99.3, 10.0), (98.8, 8.6)], 0.65, 40),           # Dawna / Tenasserim
    ([(98.4, 8.5), (99.0, 7.6), (99.6, 6.8)], 0.4, 25),                                                        # Phuket ranges
    ([(97.5, 23.0), (98.5, 21.0), (99.0, 19.8)], 0.7, 70),                                                     # Shan hills
    ([(100.0, 20.5), (100.6, 19.0), (101.0, 17.8)], 0.6, 45),                                                  # N Thai highlands
    ([(101.2, 17.4), (101.3, 16.0), (101.6, 15.0)], 0.4, 55),                                                 # Phetchabun
    ([(101.0, 21.8), (102.3, 20.8), (103.5, 20.2), (104.5, 19.6), (105.3, 18.7)], 0.8, 70),                    # N Laos
    ([(105.3, 18.7), (106.0, 17.4), (106.9, 16.2), (107.6, 14.8), (108.1, 13.2), (108.4, 12.0)], 0.75, 55),    # Annamite
    ([(102.9, 12.4), (103.4, 11.8), (103.9, 11.3)], 0.55, 40),                                                 # Cardamom
    ([(94.0, 21.5), (94.4, 19.5), (94.9, 17.5), (95.0, 16.0)], 0.6, 35),                                       # Arakan Yoma
    ([(99.0, 25.5), (101.0, 24.2), (103.0, 24.5), (105.0, 23.0)], 0.75, 90),                                   # Yunnan
    ([(110.0, 1.0), (111.5, 1.2), (113.0, 1.0)], 0.5, 45),                                                     # W Borneo
    ([(106.5, -6.9), (108.0, -7.2), (110.0, -7.4), (112.5, -7.8)], 0.7, 25),                                   # Java
]
RANGES_FINE = []                                                                # the Chao Phraya delta is flat

def _height(lev, ranges, d_land, land, fine):
    H, W, res = lev.H, lev.W, lev.res
    if fine:
        n = fbm_km(lev, 30, 8, 1); det = fbm_km(lev, 3, 5, 9); ridged = 1 - np.abs(fbm_km(lev, 9, 7, 2) * 2 - 1)
    else:
        n = fbm(H, W, base=8, octaves=8, seed=1); det = fbm(H, W, base=90, octaves=4, seed=9)
        ridged = 1 - np.abs(fbm(H, W, base=45, octaves=6, seed=2) * 2 - 1)
    q = 4
    small = np.zeros((H // q, W // q), np.float32)
    for pts, hgt, wid in ranges:
        px = np.array([lev.ll2px(lo, la) for lo, la in pts]) / q
        lay = np.zeros_like(small)
        cv2.polylines(lay, [np.round(px * 8).astype(np.int32)], False, 1.0, 1, cv2.LINE_AA, shift=3)
        sig = max(0.6, wid / res / q / 2)
        lay = cv2.GaussianBlur(lay, (0, 0), sig)
        lay = lay / (lay.max() + 1e-6) * hgt
        small = np.maximum(small, lay)
    rmask = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if fine:
        height = 0.03 * n + 0.015 * det + rmask
        coast_fade = np.clip(d_land / 8.0, 0, 1) ** 0.8
    else:
        height = 0.18 * n + 0.05 * det + rmask * (0.25 + 0.95 * ridged ** 1.5)
        coast_fade = np.clip(d_land / 45.0, 0, 1) ** 0.6
    height = height * coast_fade * land
    return cv2.GaussianBlur(height.astype(np.float32), (0, 0), 0.8)

def _hillshade(height, land, res, fine):
    hp = height - cv2.GaussianBlur(height, (0, 0), (0.6 if fine else 9.0) / res)
    k = 320.0 if fine else 95.0
    gx = (cv2.Sobel(hp, cv2.CV_32F, 1, 0, ksize=3) + 0.3 * cv2.Sobel(height, cv2.CV_32F, 1, 0, ksize=3)) / 8
    gy = (cv2.Sobel(hp, cv2.CV_32F, 0, 1, ksize=3) + 0.3 * cv2.Sobel(height, cv2.CV_32F, 0, 1, ksize=3)) / 8
    hill = np.clip(0.5 + (gx + gy) * 0.7071 * k, 0, 1)
    return (hill * land + 0.5 * (~land)).astype(np.float32)

STOPS = [(0, (70, 210, 205)), (6, (40, 175, 198)), (35, (24, 118, 176)), (200, (16, 72, 140)), (600, (10, 40, 96))]

def _colour(lev, height, hill, d_land, d_sea, land, fine):
    H, W = lev.H, lev.W
    tone = fbm_km(lev, 12 if fine else 240, 7 if fine else 6, 3)
    sn = fbm_km(lev, 25 if fine else 200, 5, 4)
    canopy = fbm_km(lev, 0.35, 3, 13, persist=0.6) if fine else None
    deep = np.array([52, 92, 34], np.float32); warm = np.array([96, 134, 54], np.float32)
    olive = np.array([142, 150, 84], np.float32); sand = np.array([214, 196, 146], np.float32)
    rock = np.array([128, 112, 92], np.float32); mang = np.array([38, 74, 40], np.float32)
    mud = np.array([150, 140, 108], np.float32)
    rgb = np.zeros((H, W, 3), np.uint8)
    paddy = _paddy(lev, d_land) if fine else None
    lat_all = np.linspace(lev.box[3], lev.box[1], H, dtype=np.float32)
    B = 512
    for y0 in range(0, H, B):
        y1 = min(H, y0 + B); sl = slice(y0, y1)
        lat = lat_all[sl][:, None]; tn = tone[sl]; hg = height[sl]; dl = d_land[sl]; ds = d_sea[sl]; ld = land[sl]; hl = hill[sl]
        tt = np.clip((tn - 0.35) * 2.2, 0, 1)[..., None]
        col = deep * (1 - tt) + warm * tt
        if fine:
            cn = (canopy[sl] - 0.5)[..., None]
            col = col * (1 + cn * 0.55)
            pf = paddy[sl]
            col = col * (1 - pf[..., 3:]) + pf[..., :3] * pf[..., 3:]
            mg = np.clip(1 - dl / 2.5, 0, 1)[..., None] * 0.8                     # mangrove belt on the coast
            col = col * (1 - mg) + mang * mg
            md = np.clip(1 - dl / 0.12, 0, 1)[..., None] * 0.7
            col = col * (1 - md) + mud * md
        else:
            dry = (np.clip((lat - 13.0) / 6.0, 0, 1) * np.clip((tn - 0.45) * 3, 0, 1))[..., None]
            col = col * (1 - dry) + olive * dry
            beach = np.clip(1 - dl / 2.2, 0, 1)[..., None] * 0.85
            col = col * (1 - beach) + sand * beach
        hr = np.clip((hg - (1.15 if fine else 0.75)) / 0.35, 0, 1)[..., None] * 0.5; col = col * (1 - hr) + rock * hr
        dd = ds + (sn[sl] - 0.5) * (6 if fine else 30)
        sea = np.full(col.shape, STOPS[0][1], np.float32)
        for (d0, _), (d1, c1) in zip(STOPS[:-1], STOPS[1:]):
            k = np.clip((dd - d0) / (d1 - d0), 0, 1)[..., None]
            sea = sea * (1 - k) + np.array(c1, np.float32) * k
        foam_w = 0.08 if fine else 0.9
        foam = (np.clip(1 - ds / foam_w, 0, 1) * (~ld))[..., None] * 0.45
        sea = sea * (1 - foam) + np.array([235, 245, 240], np.float32) * foam
        out = np.where(ld[..., None], col * (0.68 + 0.64 * hl[..., None]), sea)
        rgb[sl] = np.clip(out, 0, 255).astype(np.uint8)
    return rgb

def _paddy(lev, d_land):
    """rice-field patchwork for the delta: small rectangles of fresh green, yellow-green and flooded olive"""
    H, W = lev.H, lev.W
    r = np.random.default_rng(41)
    cw, ch = 9, 6                                                             # ~270 x 180 m fields
    gh, gw = H // ch + 2, W // cw + 2
    v = r.random((gh, gw)).astype(np.float32)
    f = cv2.resize(v, (gw * cw, gh * ch), interpolation=cv2.INTER_NEAREST)[:H, :W]
    c0 = np.array([104, 146, 62], np.float32); c1 = np.array([128, 152, 70], np.float32); c2 = np.array([92, 126, 66], np.float32)
    col = np.where((f < 0.45)[..., None], c0, np.where((f < 0.8)[..., None], c1, c2))
    yy, xx = np.mgrid[0:H, 0:W]
    dyke = ((yy % ch) == 0) | ((xx % cw) == 0)
    col = np.where(dyke[..., None], col * 0.9, col)
    a = np.clip((fbm_km(lev, 5, 5, 42) - 0.38) * 3.0, 0, 1) * np.clip((d_land - 1.5) / 2.0, 0, 1) * 0.5
    return np.concatenate([col, a[..., None]], -1).astype(np.float32)

def _city(lev, urban, hill):
    """KL today: a grey-beige grid of blocks, roads, parks; blended over the forest by the 'urban' mask"""
    H, W = lev.H, lev.W
    r = np.random.default_rng(21)
    cell = 6                                                                  # 120 m blocks
    gh, gw = H // cell + 2, W // cell + 2
    v = r.random((gh, gw)).astype(np.float32)
    blocks = cv2.resize(v, (gw * cell, gh * cell), interpolation=cv2.INTER_NEAREST)[:H, :W]
    base = np.array([168, 164, 156], np.float32)
    roof = np.stack([blocks * 56 + 118, blocks * 56 + 120, blocks * 54 + 120], -1)
    red = (blocks > 0.93)[..., None]
    roof = np.where(red, np.array([176, 104, 80], np.float32), roof)
    white = (blocks < 0.08)[..., None]
    roof = np.where(white, np.array([232, 230, 224], np.float32), roof)
    yy, xx = np.mgrid[0:H, 0:W]
    road = ((yy % cell) == 0) | ((xx % cell) == 0)
    big = ((yy % (cell * 9)) < 2) | ((xx % (cell * 9)) < 2)
    col = np.where(road[..., None], base * 0.85, roof)
    col = np.where(big[..., None], np.array([206, 202, 194], np.float32), col)
    park = (fbm_km(lev, 3, 5, 22) > 0.62)[..., None]
    col = np.where(park, np.array([84, 128, 60], np.float32), col)
    col = col * (0.8 + 0.4 * hill[..., None])
    dens = fbm_km(lev, 4, 6, 23)
    um = cv2.GaussianBlur(urban.astype(np.float32) / 255, (0, 0), 1.2 / lev.res)
    um = np.clip((um + (dens - 0.5) * 0.9 - 0.35) * 3.0, 0, 1)
    return np.clip(col, 0, 255).astype(np.uint8), (um * 255).astype(np.uint8)

def _clouds(lev, fine):
    if fine:
        cl = fbm_km(lev, 14, 6, 5)
        cl = np.clip((cl - 0.6) * 4.0, 0, 1)
        return (cv2.GaussianBlur(cl, (0, 0), 3) * 255).astype(np.uint8)
    cl = fbm(lev.H // 2, lev.W // 2, base=9, octaves=6, seed=5)
    cl = np.clip((cl - 0.56) * 5.0, 0, 1)
    cl = cv2.GaussianBlur(cl, (0, 0), 2.5)
    return cv2.resize((cl * 255).astype(np.uint8), (lev.W, lev.H), interpolation=cv2.INTER_LINEAR)

def _build(lev, masks, fine):
    land = (masks["land"] > 127) & ~(masks["lakes"] > 127)
    if fine:                                                                 # ragged, natural coastline
        lu8 = land.astype(np.uint8)
        sd = (cv2.distanceTransform(lu8, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - lu8, cv2.DIST_L2, 5)) * lev.res
        nz = (fbm_km(lev, 4, 6, 31, persist=0.6) - 0.5) * 2.4
        land = (sd + nz) > 0
        sea = (~land).astype(np.uint8)                                       # keep only sea joined to the open water
        n, lab = cv2.connectedComponents(sea, connectivity=4)
        keep = set(np.unique(lab[-3:, :])) - {0}
        land = ~np.isin(lab, list(keep))
    lu8 = land.astype(np.uint8)
    d_land = cv2.distanceTransform(lu8, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) * lev.res
    d_sea = cv2.distanceTransform(1 - lu8, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) * lev.res
    height = _height(lev, RANGES_FINE if fine else RANGES, d_land, land, fine)
    hill = _hillshade(height, land, lev.res, fine)
    rgb = _colour(lev, height, hill, d_land, d_sea, land, fine)
    out = dict(rgb=rgb, hill=(hill * 255).astype(np.uint8), clouds=_clouds(lev, fine),
               dland=np.clip(d_land / (0.05 if fine else 1.0), 0, 255).astype(np.uint8))
    if fine:
        out["city"], out["urban"] = _city(lev, masks["urban"], hill)
    return out

def build():
    path = os.path.join(geo.CACHE, "tex.npz")
    if os.path.exists(path):
        return dict(np.load(path))
    out = _build(geo.COARSE, geo.build(), False)
    det = fbm(512, 512, base=16, octaves=4, seed=11)
    out["detail"] = ((det - det.mean()) / (det.std() + 1e-6) * 40 + 128).clip(0, 255).astype(np.uint8)
    np.savez(path, **out)
    prev = cv2.resize(out["rgb"], (geo.W // 5, geo.H // 5), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(geo.CACHE, "tex_preview.jpg"), prev[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
    return out

def build_fine():
    path = os.path.join(geo.CACHE, "tex_fine.npz")
    if os.path.exists(path):
        return dict(np.load(path))
    out = _build(geo.FINE, geo.build_fine(), True)
    np.savez(path, **out)
    lev = geo.FINE
    prev = cv2.resize(out["rgb"], (lev.W // 4, lev.H // 4), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(geo.CACHE, "tex_fine_preview.jpg"), prev[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
    a = out["urban"][..., None].astype(np.float32) / 255
    today = out["rgb"] * (1 - a) + out["city"] * a
    prev = cv2.resize(today.astype(np.uint8), (lev.W // 4, lev.H // 4), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(geo.CACHE, "tex_fine_today.jpg"), prev[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
    return out

if __name__ == "__main__":
    import time; t = time.time(); build(); print("coarse", round(time.time() - t, 1)); build_fine(); print("fine", round(time.time() - t, 1))
