#!/usr/bin/env python3
"""Real terrain for the film. Heights: public elevation tiles (SRTM 2000, public domain, via the open 'terrarium' tile set).
SRTM saw the lake already full, so the drowned valley is rebuilt here: slopes carry on down from the real shoreline to a river bed.
World metres: x east, z south, y above sea level; origin = the power station yard. usage: terrain.py <folder with d11/d12/d13.npz>"""
import sys, os, json, numpy as np
from scipy import ndimage as ni
from scipy.sparse.csgraph import dijkstra
S = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "geo"); os.makedirs(O, exist_ok=True)
D = {z: np.load(f"{S}/d{z}.npz") for z in (10, 11, 12, 13)}
def sample(z, X, Zz, a=None, o=1): d = D[z]; m = float(d["mpp"]); return ni.map_coordinates(d["h"] if a is None else a, [Zz / m + float(d["py"]) - .5, X / m + float(d["px"]) - .5], order=o, mode="nearest")
CREST = np.array([(-278, -400), (-278, 110), (-268, 180), (-240, 245), (-200, 296), (-150, 332), (-50, 380)], float)
RIVER = np.array([(-300, 10), (-120, 40), (30, 50), (105, 20), (140, -80), (250, -230), (400, -335), (600, -430), (800, -540), (1000, -800), (1250, -1000), (1450, -1330), (1560, -1700), (1900, -2100), (2300, -2700), (2700, -3400), (3400, -4300), (4200, -5600)], float)
def dseg(P, L):
    best = np.full(P.shape[:-1], 1e9)
    for a, b in zip(L[:-1], L[1:]):
        d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); best = np.minimum(best, np.hypot(*(np.moveaxis(P - a - t[..., None] * d, -1, 0))))
    return best
def fbm(shape, step, base, seed, octv=5):
    r = np.random.default_rng(seed); out = np.zeros(shape); amp = 1; tot = 0
    for o in range(octv):
        c = max(2, base / 2 ** o / step); g = r.standard_normal((int(shape[0] / c) + 4, int(shape[1] / c) + 4)); yy, xx = np.mgrid[0:shape[0], 0:shape[1]] / c + 1
        out += amp * ni.map_coordinates(g, [yy, xx], order=3); tot += amp; amp *= .52
    return out / tot
# ---- find the real water body on the 19 m tiles, then keep it as a soft 38 m mask ----
W_ = np.load(f"{S}/d13w.npz"); hw = W_["h"]; mw = float(W_["mpp"]); wy, wx = float(W_["py"]), float(W_["px"])
c = (hw < 146.6) & (hw > 118); c[int(wy - 420 / mw):int(wy + 420 / mw), int(wx - 262 / mw):] = False; c = c & ~((np.arange(hw.shape[1]) > wx - 262 / mw)[None, :] & (np.arange(hw.shape[0]) < wy + 395 / mw)[:, None] & (np.arange(hw.shape[0]) > wy - 420 / mw)[:, None])
lab, n = ni.label(c); L13 = lab == lab[int(wy), int(wx - 900 / mw)]; core = ni.binary_opening(L13, iterations=1); hol, k = ni.label(~L13); sz = np.bincount(hol.ravel()); L13 |= (sz < 5)[hol] & ~L13
hol, k = ni.label(~L13); sz = np.bincount(hol.ravel())[1:]; real = {"km2": round(float(L13.sum() * mw * mw / 1e6), 1), "islands_over_1800m2": int((sz >= 5).sum() - 1)}; print("lake from data:", real, "| official 370 km2, 340 islands"); json.dump(real, open(f"{O}/lake.json", "w"))
soft13 = ni.gaussian_filter(L13.astype(np.float32), .8)
def lakeat(X, Zz): return ni.map_coordinates(soft13, [Zz / mw + wy - .5, X / mw + wx - .5], order=1, mode="constant")
m = 38.0; px, py = 1250.0, 900.0; yy, xx = np.mgrid[0:1800, 0:1500]; X12 = (xx + .5 - px) * m; Z12 = (yy + .5 - py) * m; lake = lakeat(X12, Z12) > .5
def valley(X, Zz, h, step, soft):
    """rebuild the ground under the lake and under the dam"""
    P = np.stack([X, Zz], -1); dc = dseg(P, CREST); foot = (X > -620) & (X < 175) & (Zz > -430) & (Zz < 400) & (dc < 330) & (h < 160); lk = soft > .5
    unk = lk | foot; d, (iy, ix) = ni.distance_transform_edt(unk, return_indices=True); d *= step; hs = ni.gaussian_filter(np.where(lk, 145, h), 40 / step); e = ni.gaussian_filter(hs[iy, ix], 60 / step)
    sl = .40 + .16 * fbm(h.shape, step, 900, 3, 3); dep = d * np.clip(sl, .22, .7); rid = fbm(h.shape, step, 620, 4); g = np.minimum(e, 145.5) - 1.5 - dep - np.abs(rid) * np.minimum(dep, 60) * .75 + rid * np.minimum(dep, 40) * .5
    floor = 17 + 5 * (fbm(h.shape, step, 500, 5) + .4) + np.maximum(0, np.hypot(X, Zz) - 5500) * .0035; g = np.where(g < floor + 14, floor + 14 * np.exp(np.clip((g - floor - 14) / 14, -30, 0)), g)
    # a natural bank on dry land right at the water, so the shore is not a step
    out = np.where(unk, g, h); b1 = ni.gaussian_filter(out, 22 / step); b2 = ni.gaussian_filter(out, 45 / step); ds = ni.distance_transform_edt(~unk) * step; w = np.where(unk, np.clip(d / 50, 0, 1), 0); near = np.where(unk, 1, np.clip(1 - ds / 45, 0, 1))
    r = out * (1 - near) + b1 * near; r = r * (1 - w * .7) + b2 * w * .7; dl = ni.distance_transform_edt(~lk) * step; dry = ~unk & (dl < 60) & (h > 100); return np.where(dry, np.maximum(r, 145.4 + np.minimum(dl, 60) * .12), r), unk, d
def channel(g, X, Zz, L, half=27, bed=7.0, bank=1.5):
    d = dseg(np.stack([X, Zz], -1), L); near = d < 420; t = np.clip((d - half) / 150, 0, 1); lo = 16.5 + 26 * t ** 1.6; g = np.where(near & (g < 95), np.minimum(g, lo + np.maximum(0, g - lo) * np.clip((d - half) / 260, 0, 1)), g); k = np.clip((d - half * .55) / (half * .75), 0, 1); return np.where(d < half * 1.4, np.minimum(g, bed + (16.8 - bed) * k ** 1.3 + 0), g)
CHL = np.array([(-42, 384), (10, 338), (60, 290), (95, 235), (122, 180), (160, 130), (200, 85)], float); CHR = np.array([(96, 452), (118, 385), (132, 325), (147, 280), (165, 235), (205, 165), (250, 106)], float); CHY = [145.6, 141, 126, 110, 94, 76, 60]
def site(g, X, Zz):
    """spillway cut, approach pool, power station yard, the knoll where the herd was trapped"""
    u = np.linspace(0, 1, 160); k = np.linspace(0, 1, 7); f = lambda P: np.stack([np.interp(u, k, P[:, 0]), np.interp(u, k, P[:, 1])], 1); a, b = f(CHL), f(CHR); y = np.interp(u, k, CHY); v = np.linspace(0, 1, 30)[None, :, None]; pts = (a[:, None] * (1 - v) + b[:, None] * v).reshape(-1, 2); yy_ = np.repeat(y, 30)
    from scipy.spatial import cKDTree
    d, i = cKDTree(pts).query(np.stack([X, Zz], -1).reshape(-1, 2), distance_upper_bound=60); d = d.reshape(X.shape); i = np.minimum(i, len(pts) - 1).reshape(X.shape); cy = yy_[i] - 2.4; side = (X - 60) * .4 + (Zz - 300) < 0
    w = np.clip((d - 15) / 32, 0, 1); g = np.where(d < 58, np.where(g > cy, np.minimum(g, cy + np.maximum(0, d - 14) * 1.25), g * w + cy * (1 - w)), g)
    p = (X > -175) & (X < 100) & (Zz > 352 + np.maximum(0, X + 40) * .55) & (Zz < 470); g = np.where(p, np.clip(g, 126, 139), g); hd = np.hypot((X + 200) / 1.3, Zz - 352); g = np.where((hd < 45) & (g < 150), np.maximum(g, 150 - hd * .32), g)
    dy = np.maximum(np.maximum(0 - X, X - 128), np.maximum(-292 - Zz, Zz - 128)); dy = np.maximum(dy, (X - 128) * .8 + (Zz + 130) * .6 * (Zz > -130)); dy = np.maximum(dy, -400); w = np.clip(dy / 26, 0, 1); rv = dseg(np.stack([X, Zz], -1), RIVER) > 44; g = np.where((dy < 26) & rv, 22.5 * (1 - w) + g * w, g)
    c_, s_ = np.cos(-.36), np.sin(-.36); lx = (X + 640) * c_ - (Zz + 66) * s_; lz = (X + 640) * s_ + (Zz + 66) * c_; dd = np.maximum(np.abs(lx) - 30, np.maximum(-lz - 4, lz - 78)); w = np.clip(dd / 26, 0, 1); g = np.where(dd < 26, np.minimum(g, 6 + np.maximum(0, dd) * 1.3), g)
    kn = 121 - (np.hypot((X + 1760) / 1.25, Zz - 190) / 9.5) ** 1.35 + 2 * np.sin(X * .05) * np.cos(Zz * .045); return np.maximum(g, np.where(np.hypot(X + 1760, Zz - 190) < 420, kn, -99))
# river line through the drowned valley: the path that stays deepest, from the far west arm to the dam
mk = ni.zoom(lake[::1, ::1].astype(float), .5, order=1) > .5; st = 2 * m; ed = ni.distance_transform_edt(mk) * st; H2, W2 = mk.shape; idx = -np.ones(mk.shape, int); ids = np.argwhere(mk); idx[mk] = np.arange(len(ids))
from scipy.sparse import coo_matrix
I, J, C = [], [], []
for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
    a = idx[max(0, -dy):H2 - max(0, dy), max(0, -dx):W2 - max(0, dx)]; b = idx[max(0, dy):, max(0, dx):W2 + min(0, dx)][:a.shape[0], :a.shape[1]]; ok = (a >= 0) & (b >= 0); ea = ed[mk]; c = np.hypot(dx, dy) * (1 + (260 / (ea[a[ok]] + 25)) ** 1.6); I.append(a[ok]); J.append(b[ok]); C.append(c)
G = coo_matrix((np.concatenate(C), (np.concatenate(I), np.concatenate(J))), shape=(len(ids),) * 2).tocsr()
def node(x, z): q = np.array([(z / m + py) / 2, (x / m + px) / 2]); return int(np.argmin(((ids - q) ** 2).sum(1)))
s0 = node(-420, 0); dist, pred = dijkstra(G, directed=False, indices=s0, return_predecessors=True); lines = []
for tx, tz in ((-15800, 2500), (-6200, -8500), (-5200, 3600)):
    n_ = node(tx, tz); pts = []
    while n_ != s0 and n_ >= 0: pts.append(((ids[n_][1] * 2 + 1 - px) * m, (ids[n_][0] * 2 + 1 - py) * m)); n_ = pred[n_]
    p = np.array(pts)[::3]; p = ni.gaussian_filter1d(p, 2.2, axis=0, mode="nearest"); w = np.arange(len(p)); p[:, 1] += 45 * np.sin(w * .55); p[:, 0] += 25 * np.sin(w * .37 + 1); lines.append(p)
up = np.vstack([lines[0], RIVER[0]]); print("river points", [len(l) for l in lines])
def build(x0, x1, z0, z1, step, z):
    nx, nz = int(round((x1 - x0) / step)) + 1, int(round((z1 - z0) / step)) + 1; X, Zz = np.meshgrid(x0 + np.arange(nx) * step, z0 + np.arange(nz) * step); h = ni.gaussian_filter(sample(z, X, Zz, o=3), 16 / step) if z > 12 else sample(z, X, Zz)
    lm = lakeat(X, Zz)
    g, unk, d = valley(X, Zz, h, step, lm)
    for l in lines: g = channel(g, X, Zz, np.vstack([l, RIVER[0]]) if l is lines[0] else l, 24)
    g = channel(g, X, Zz, RIVER, 33, 6.0)
    if z == 13: g = site(g, X, Zz)
    return X, Zz, g.astype(np.float32), unk, d
def save(name, g, x0, z0, step): (np.clip(np.round(g * 10), -32000, 32000)).astype("<i2").tofile(f"{O}/{name}.bin"); META[name] = dict(nx=g.shape[1], nz=g.shape[0], x0=x0, z0=z0, step=step)
META = {}
X, Zz, g, unk, d = build(-7400, 3400, -4400, 4400, 14, 13); save("near", g, -7400, -4400, 14)
bm = ni.gaussian_filter(ni.binary_dilation((unk & (X < np.interp(Zz, [-430, 110, 180, 245, 296, 332], [-274, -274, -264, -236, -196, -146]))) | ((X > -300) & (X < 110) & (Zz > np.interp(X, [-268, -240, -200, -150, -50, 0, 110], [180, 245, 296, 332, 380, 392, 440])) & (Zz < 900) & (g < 146)), iterations=2).astype(float), 1); P_ = np.stack([X, Zz], -1); sg = np.full(X.shape, 1e9); sd_ = np.zeros(X.shape)
for a, b in zip(CREST[:-1], CREST[1:]):
    e_ = b - a; t_ = np.clip(((P_ - a) @ e_) / (e_ @ e_), 0, 1); q_ = P_ - a - t_[..., None] * e_; dd_ = np.hypot(q_[..., 0], q_[..., 1]); s_ = np.sign(q_[..., 0] * e_[1] - q_[..., 1] * e_[0]); sd_ = np.where(dd_ < sg, dd_ * s_, sd_); sg = np.minimum(sg, dd_)
bm = np.where((sd_ > 3) & (sd_ < 320) & (X < 160), 0, bm); (bm * 255).astype(np.uint8).tofile(f"{O}/basin.bin")
X, Zz, g2, u2, _ = build(-44000, 18000, -30000, 30000, 110, 12); save("mid", g2, -44000, -30000, 110)
X, Zz, g3, u3, _ = build(-110000, 90000, -100000, 100000, 500, 10); save("far", np.where(u3, 146, g3), -110000, -100000, 500)
X, Zz, g4, u4, _ = build(-50000, 1200, -25600, 25600, 40, 12); g4 = np.where(u4 | (X < -300), g4, 400); g4 = np.where(u4 & (lakeat(X, Zz) > .5), np.minimum(g4, 144.2), np.maximum(g4, np.where(X < -300, 145.3, 400))); reach = ni.label(g4 < 145)[0]; reach = reach == reach[640, int((50000 - 900) / 40)]; save("lake", np.where(reach, g4, np.maximum(g4, 150)), -50000, -25600, 40); print("flood area km2 at 145", round(reach.sum() * 40 ** 2 / 1e6))
META["river"] = [[round(float(a)), round(float(b))] for a, b in np.vstack([lines[0], RIVER])]; META["arms"] = [[[round(float(a)), round(float(b))] for a, b in l] for l in lines[1:]]; META["crest"] = CREST.tolist(); json.dump(META, open(f"{O}/meta.json", "w"))
from PIL import Image
def hs(g, s, wl): gy, gx = np.gradient(g, s); v = np.clip(.55 + (-gx - gy) * .8, 0, 1); r = np.stack([v * .8, v * .95, v * .6], -1); w = g < wl; r[w] = [.1, .35, .5]; return Image.fromarray((np.clip(r, 0, 1) * 255).astype(np.uint8))
im = Image.new("RGB", (1560, 2 * 640)); a = hs(g, 14, 14); b = hs(np.where(bm > .5, g, 999), 14, 145); im.paste(a, (0, 0)); im.paste(b.resize(a.size), (780, 0)); c = hs(g4, 40, 14); c.thumbnail((640, 640)); e = hs(np.where(reach, g4, 900), 40, 145); e.thumbnail((640, 640)); im.paste(c, (0, 640)); im.paste(e, (780, 640)); im.save(f"{S}/terrain.jpg")
