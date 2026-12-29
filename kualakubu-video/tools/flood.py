#!/usr/bin/env python3
"""The water is not drawn by hand: a small shallow-water solver (first-order HLL, hydrostatic reconstruction, Manning friction) runs over the baked ground.
Two runs: "town" = the wave coming down the valley into the old town, "dam" = the pond emptying through the broken dam (illustration).
usage: flood.py town|dam <folder with ga.npy, B.npy> ; writes assets/geo/<name>.bin.gz : per frame int16 surface (cm over 40 m), int8 vx, int8 vz (dm/s)"""
import sys, os, json, gzip, numpy as np
from scipy import ndimage as ni
name, S = sys.argv[1:3]; O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "geo"); ga, B0 = np.load(f"{S}/ga.npy"), np.load(f"{S}/B.npy"); M = json.load(open(f"{O}/meta.json"))
X0, X1, Z0, Z1, st, TE, OUT = dict(town=(-260, 200, -140, 600, 4., 100, 1.), dam=(-720, -520, -130, 420, 2., 46, .5))[name]
nx, nz = int((X1 - X0) / st) + 1, int((Z1 - Z0) / st) + 1; X, Z = np.meshgrid(X0 + st * np.arange(nx), Z0 + st * np.arange(nz)); smp = lambda a: ni.map_coordinates(a, [(Z + 2300) / 4, (X + 1200) / 4], order=1, mode="nearest"); z0, B = smp(ga), smp(B0); G = 9.81
if name == "town":
    man = np.where(z0 > B + 2.4, .036, .03); h = np.maximum(B - z0, 0); T0 = 0; src = Z < -108
    zb = lambda t: z0
else:
    dx, dz, pond = M["dam"]["x"], M["dam"]["z"], M["dam"]["pond"]; axis = dx + 16 * np.sin((Z - 40) / 95.); wall = np.abs(Z - dz) < 3.2; man = np.full(z0.shape, .034); h = np.where(Z < dz - 2, np.maximum(pond - z0, 0), np.maximum(B - z0, 0)); h[wall] = 0
    def zb(t):
        half = np.interp(t, [0, 1.2, 4, 9, 20], [0, 7, 17, 25, 29]); k = np.clip((half - np.abs(X - axis - 2)) / 3., 0, 1); low = np.interp(t, [0, .8, 3.5], [0, .35, 1.]); top = pond + 1.6; return np.where(wall, np.maximum(z0, top * (1 - k * low) + z0 * k * low), z0)
hu = np.zeros_like(h); hv = np.zeros_like(h)
def hll(hl, ul, vl, hr, ur, vr):
    cl, cr = np.sqrt(G * hl), np.sqrt(G * hr); sl, sr = np.minimum(ul - cl, ur - cr), np.maximum(ul + cl, ur + cr); sl, sr = np.minimum(sl, 0), np.maximum(sr, 0); d = np.maximum(sr - sl, 1e-6); F = []
    for a, b, fa, fb in ((hl, hr, hl * ul, hr * ur), (hl * ul, hr * ur, hl * ul * ul + G / 2 * hl * hl, hr * ur * ur + G / 2 * hr * hr), (hl * vl, hr * vr, hl * ul * vl, hr * ur * vr)): F.append((sr * fa - sl * fb + sl * sr * (b - a)) / d)
    return F
def sweep(h, hu, hv, z): # fluxes along the last axis
    u = np.where(h > .02, hu / np.maximum(h, .02), 0); v = np.where(h > .02, hv / np.maximum(h, .02), 0); zl, zr = z[:, :-1], z[:, 1:]; zm = np.maximum(zl, zr); hl = np.maximum(h[:, :-1] + zl - zm, 0); hr = np.maximum(h[:, 1:] + zr - zm, 0); f = hll(hl, u[:, :-1], v[:, :-1], hr, u[:, 1:], v[:, 1:]); L = f[1] + G / 2 * (h[:, :-1] ** 2 - hl ** 2); R = f[1] + G / 2 * (h[:, 1:] ** 2 - hr ** 2)
    d = [np.zeros_like(h) for _ in range(3)]
    for k, (a, b) in enumerate(((f[0], f[0]), (L, R), (f[2], f[2]))): d[k][:, :-1] -= a; d[k][:, 1:] += b
    d[1][:, 0] += G / 2 * h[:, 0] ** 2; d[1][:, -1] -= G / 2 * h[:, -1] ** 2 # walls left and right
    return d
fr, t, nxt = [], 0., 0.; first = np.full(h.shape, 1e9)
while t < TE:
    z = zb(t); sp = np.hypot(hu, hv) / np.maximum(h, .05); dt = min(.42 * st / float((np.minimum(sp, 14) + np.sqrt(G * h)).max() + .1) / 1.4, .25, nxt - t + 1e-6 if nxt > t else 1); a = sweep(h, hu, hv, z); b = sweep(h.T, hv.T, hu.T, z.T); h1 = np.maximum(h + dt / st * (a[0] + b[0].T), 0); hu = hu + dt / st * (a[1] + b[2].T); hv = hv + dt / st * (a[2] + b[1].T); h = h1; dry = h < .02; hu[dry] = 0; hv[dry] = 0; s = np.hypot(hu, hv) / np.maximum(h, .02); fz = 1 + dt * G * man ** 2 * s / np.maximum(h, .06) ** (4 / 3.); hu /= fz; hv /= fz; t += dt
    lim = np.minimum(1, 13 / np.maximum(s, 1e-6)); hu *= lim; hv *= lim
    if name == "town":
        lv = np.interp(t, [0, 3, 70, 100], [4, 9.4, 9.2, 8.4]); q = src; h[q] = np.maximum(B[q] + lv - z0[q], 0); hv[q] = h[q] * np.interp(t, [0, 3, 100], [3, 7, 5]); hu[q] = 0; e = slice(-3, None); h[e] = np.maximum(h[-4], 0); hu[e] = hu[-4]; hv[e] = np.maximum(hv[-4], 0)
    else: e = slice(-3, None); h[e] = h[-4]; hv[e] = np.maximum(hv[-4], 0)
    first = np.where((h > .3) & (first > 1e8), t, first)
    if t >= nxt - 1e-5:
        nxt += OUT; wet = h > .04; eta = np.where(wet, z0 + h, -1e3); e2 = eta.copy() # carry the surface a few cells under dry land, so the shore is where the ground cuts it
        for _ in range(3):
            m = ni.maximum_filter(e2, 3); e2 = np.where(e2 < -500, m - .02, e2); e2[e2 < -500] = -1e3
        e2 = np.where(wet, eta, np.where(e2 > -500, np.minimum(e2, z0 - .12), z0 - 2)); vx = np.where(wet, hu / np.maximum(h, .1), 0); vz = np.where(wet, hv / np.maximum(h, .1), 0); q = lambda v: np.clip(np.round(v * 10), -127, 127).astype("i1").tobytes(); fr.append(np.clip(np.round((e2 - 40) * 100), -32000, 32000).astype("<i2").tobytes() + q(vx) + q(vz))
        if len(fr) % (15 if name == "town" else 10) == 1:
            pr = [(62, 80), (60, 200), (45, 330), (30, 440)] if name == "town" else [(dx - 5, 100), (dx - 5, 140), (dx - 12, 200), (dx - 14, 300)]; print(f"t {t:5.1f}", [f"{h[int((c - Z0) / st), int((a - X0) / st)]:.1f}m {np.hypot(vx, vz)[int((c - Z0) / st), int((a - X0) / st)]:.1f}" for a, c in pr], flush=True)
raw = b"".join(fr); open(f"{O}/{name}.bin.gz", "wb").write(gzip.compress(raw, 9)); M[name] = dict(M.get(name, {}), nx=nx, nz=nz, x0=X0, z0=Z0, step=st, n=len(fr), dt=OUT); json.dump(M, open(f"{O}/meta.json", "w"), separators=(",", ":")); print(name, nx, nz, len(fr), "frames", len(raw) >> 20, "MB ->", os.path.getsize(f"{O}/{name}.bin.gz") >> 10, "KB")
