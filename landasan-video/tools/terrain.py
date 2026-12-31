#!/usr/bin/env python3
"""Real ground for the film, one folder per place. Heights: public elevation tiles (open 'terrarium' set). Railway, river, cliff, roads, houses: OpenStreetMap (ODbL).
World metres: x east, z south, y up. Places: gm Gua Musang, ku Kusial (Guillemard bridge), tb cliff viaduct on the Kwae Noi, sea = a made-up Kelantan beach.
usage: terrain.py <folder with dem/ and osm/> [gm ku tb sea]"""
import sys, os, json, math, numpy as np
from scipy import ndimage as ni
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFilter
S = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "geo"); KZ = 110574
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
rs = np.random.RandomState(4); NZ_ = [rs.rand(256, 256) for _ in range(4)]
def fbm(X, Z, w):
    o = 0
    for k in range(4): f = 2 ** k / w; o = o + .5 ** k * (ni.map_coordinates(NZ_[k], [(Z * f) % 256, (X * f) % 256], order=1, mode="grid-wrap") - .5)
    return o
def dense(p, st=2.):
    out = []
    for (a, b), (c, d) in zip(p[:-1], p[1:]):
        n = max(1, int(math.hypot(c - a, d - b) / st)); out += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
    return np.array(out + [p[-1]])
def even(p, st):  # smooth, evenly spaced
    p = dense(p, 1.); p = np.stack([ni.gaussian_filter1d(p[:, i], 9, mode="nearest") for i in (0, 1)], 1); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); q = np.arange(0, s[-1], st); return np.stack([np.interp(q, s, p[:, i]) for i in (0, 1)], 1)
def join(segs):
    segs = [list(s) for s in segs]; s = segs.pop(0); go = True
    while segs and go:
        go = False
        for i, t in enumerate(segs):
            if math.dist(t[0], s[-1]) < 4: s = s + t[1:]
            elif math.dist(t[-1], s[0]) < 4: s = t[:-1] + s
            elif math.dist(t[-1], s[-1]) < 4: s = s + t[::-1][1:]
            elif math.dist(t[0], s[0]) < 4: s = t[::-1][:-1] + s
            else: continue
            segs.pop(i); go = True; break
    return s
P = dict(gm=dict(LA=4.88406, LO=101.96935, box=(-1400, -1700, 651, 851)), ku=dict(LA=5.7618, LO=102.1497, box=(-1500, -1200, 751, 601)), tb=dict(LA=14.1024, LO=99.16855, box=(-900, -900, 451, 451)), sea=dict(LA=6.2, LO=102.3, box=(-900, -900, 451, 451)))
def site(name):
    c = P[name]; LA, LO = c["LA"], c["LO"]; KX = math.cos(math.radians(LA)) * 111320; W = lambda la, lo: ((lo - LO) * KX, -(la - LA) * KZ); O = f"{OUT}/{name}"; os.makedirs(O, exist_ok=True); D = {}
    X0, Z0, NX, NZ = c["box"]; X, Z = np.meshgrid(X0 + 4. * np.arange(NX), Z0 + 4. * np.arange(NZ)); meta = dict(wl=-60, name=name)
    def sample(k, X, Z, sg=0):
        d = D[k]; h = ni.gaussian_filter(d["h"], sg) if sg else d["h"]; n = 2 ** d["z"]; la = np.radians(LA - Z / KZ); lo = LO + X / KX
        px = ((lo + 180) / 360 * n - d["x0"]) * 256 - .5; py = ((1 - np.arcsinh(np.tan(la)) / math.pi) / 2 * n - d["y0"]) * 256 - .5; return ni.map_coordinates(h, [py, px], order=1, mode="nearest")
    if name != "sea":
        for k in ("14", "12", "10"):
            d = np.load(f"{S}/dem/{name}{k}.npz"); h = d["h"].copy(); m = ni.median_filter(h, 5); bad = np.abs(h - m) > (18 if k == "14" else 120); h[bad] = m[bad]; D[k] = dict(h=h, z=int(d["z"]), x0=int(d["x0"]), y0=int(d["y0"]))
    js = lambda n: json.load(open(f"{S}/osm/{n}.json"))["elements"]; geo = lambda e: [W(v["lat"], v["lon"]) for v in e["geometry"]]
    trk = None; wall = None; field = None; roads = []; bl = []; extra = {}
    if name == "gm":
        g = sample("14", X, Z, 1.6); L = [geo(e) for e in js("rail") if e["id"] in (281778739, 281778741, 1594566726, 137929646)]; t = join(L); t = [p for p in t if -3300 < p[1] < 3300]; t = t if t[0][1] > t[-1][1] else t[::-1]; trk = even(t, 4.)  # s grows to the north, towards Kuala Krai
        y = sample("14", trk[:, 0], trk[:, 1], 3.); y = ni.minimum_filter1d(y, 25); ty = ni.gaussian_filter1d(y, 60) + 1.4
        riv = [geo(e) for e in js("gmw") if e["id"] in (142685528, 142686305, 422784923)]; rv = [dense(r, 4.) for r in riv]; rw = [9., 11., 15.]
    if name == "ku":
        g = sample("14", X, Z, 2.2); b0, b1 = W(5.7628183, 102.1469496), W(5.7607847, 102.152448); L = [geo(e) for e in js("rail") if "Timur" in e["tags"].get("name", "") and e["tags"].get("railway") == "rail" and any(abs(p[0]) < 5000 and abs(p[1]) < 5000 for p in geo(e))]; L.sort(key=lambda p: -len(p)); L = sorted(L, key=lambda p: min(math.hypot(*q) for q in p)); t = join(L); t = [p for p in t if abs(p[0]) < 4000 and abs(p[1]) < 4000]; t = t if t[0][0] > t[-1][0] else t[::-1]; trk = even(t, 4.)  # s grows to the north-west, towards Tumpat
        i0 = int(np.argmin(np.hypot(*(trk - b1).T))); i1 = int(np.argmin(np.hypot(*(trk - b0).T))); s = np.arange(len(trk)) * 4.; u = np.clip((trk - b1) @ (np.array(b0) - b1) / math.dist(b0, b1) ** 2, 0, 1)
        ln = np.array(b1) + np.outer((np.arange(len(trk)) - i0) / (i1 - i0), np.array(b0) - b1); k = sm(i0 - 14, i0, np.arange(len(trk))) * sm(i1 + 14, i1, np.arange(len(trk))); trk = trk * (1 - k[:, None]) + ln * k[:, None]
        WL = 9.5; ty = np.full(len(trk), 24.); gy = np.maximum(ni.gaussian_filter1d(ni.minimum_filter1d(sample("14", trk[:, 0], trk[:, 1], 3.), 15), 40) + 1.2, 15); far = np.minimum(np.abs(np.arange(len(trk)) - (i0 + i1) / 2) - (i1 - i0) / 2, 400); ty = ty * (1 - sm(10, 230, far)) + gy * sm(10, 230, far); extra["br"] = [i0 * 4., i1 * 4.]
        mp = 1.1883; q = lambda L: [((x - 658.1) * mp, (y - 677.9) * mp) for x, y in L]; m5 = 4.753; q5 = lambda L: [((x - 740.5) * m5, (y - 681.5) * m5) for x, y in L]
        le = q5([(1010, -40), (905, 10), (840, 50), (795, 95), (778, 160), (768, 270), (752, 370), (735, 470), (712, 560)]) + q([(478, 390), (455, 470), (430, 570), (395, 625), (340, 740), (300, 830), (262, 930), (235, 1040), (207, 1140), (203, 1280)]) + q5([(630, 905), (650, 980), (680, 1060), (692, 1180), (686, 1320), (680, 1500)])
        ri = q5([(1060, 20), (960, 5), (890, 60), (850, 110), (832, 180), (825, 290), (815, 390), (795, 490), (780, 560)]) + q([(735, 350), (700, 450), (660, 540), (640, 600), (612, 690), (590, 740), (560, 820), (520, 900), (480, 980), (445, 1040), (425, 1100), (415, 1180), (420, 1280)]) + q5([(700, 920), (730, 1000), (742, 1080), (746, 1180), (752, 1320), (760, 1500)])
        poly = le + ri[::-1]; field = [[(20, -300), (190, -330), (240, 60), (330, 150), (250, 470), (30, 470), (-100, 380), (-40, 200), (30, 0)], [(-1200, 40), (-760, 60), (-700, 300), (-1200, 330)], [(420, -640), (900, -560), (860, -200), (430, -260)]]
    if name == "tb":
        g = sample("14", X, Z, 1.2); L = [geo(e) for e in js("tbr") if e["id"] in (172463888, 965824928, 965824929, 262666845, 965684385)]; t = join(L); t = [p for p in t if abs(p[0]) < 2500 and abs(p[1]) < 2500]; t = t if t[0][1] > t[-1][1] else t[::-1]; trk = even(t, 4.); WL = 40.; ty = np.full(len(trk), 54.5)
        a, b = W(14.1010784, 99.1689085), W(14.1035723, 99.1680863); extra["br"] = [4. * int(np.argmin(np.hypot(*(trk - a).T))), 4. * int(np.argmin(np.hypot(*(trk - b).T)))]; a, b = W(14.1040714, 99.1676968), W(14.1051888, 99.1664154); extra["br2"] = [4. * int(np.argmin(np.hypot(*(trk - a).T))), 4. * int(np.argmin(np.hypot(*(trk - b).T)))]
        poly = [geo(e) for e in js("tbr") if e["id"] == 754443558][0]
    if name == "sea":  # beach: the shore line runs along x, land to the north (z < 0) so the lens looks at it from the water
        WL = 0.; sh = Z - 14 * np.sin(X / 170.) - fbm(X, Z, 160) * 18; g = np.where(sh < 0, 2.3 * sm(0, -46, sh) + .8 * sm(-40, -120, sh) - .45 * sm(16, -4, sh) + .45, -sm(0, 170, sh) * 4.6 - sh * .012) - .1 + fbm(X, Z, 26) * .5 * sm(-10, -60, sh); B = np.zeros(g.shape); trk = np.array([(-4000. + 4 * i, -4000.) for i in range(100)]); ty = np.full(100, 3.)
    # ---- water ----
    if name in ("ku", "tb"):
        sc = 1.; pw, ph = NX * 4, NZ * 4; im = Image.new("L", (pw, ph), 0); ImageDraw.Draw(im).polygon([(x - X0, z - Z0) for x, z in poly], fill=255); m = np.asarray(im)[::4, ::4][:NZ, :NX] > 127; full = np.asarray(im) > 127; di = ni.distance_transform_edt(full)[::4, ::4][:NZ, :NX]; do = ni.distance_transform_edt(~full)[::4, ::4][:NZ, :NX]; wob = fbm(X, Z, 26) * 5
        B = np.where(do < 260, WL, WL - 40.); bank = (2.6 if name == "ku" else 1.6); lo = WL + bank * sm(-1, 9, do + wob) + (2.5 if name == "ku" else 1.) * sm(8, 40, do + wob); g = np.where(m, WL - .3 - 2.6 * sm(0, 26, di), np.maximum(g, lo)); g = np.where((~m) & (do < 60), np.minimum(g, WL + .5 + do * (.62 if name == "ku" else 1.4)), g); g += fbm(X, Z, 17) * .35 * (~m)
        meta["poly"] = [[round(a), round(b)] for a, b in poly]
    if name == "gm":
        PP = np.concatenate(rv); YY = []; WW = []
        for r, w0 in zip(rv, rw): yy = ni.gaussian_filter1d(np.minimum.accumulate(ni.gaussian_filter1d(sample("14", r[:, 0], r[:, 1], 2.), 12)), 30); YY.append(yy); WW.append(np.full(len(r), w0))
        YY[2] = np.minimum(YY[2], YY[1][-1]); YY = np.concatenate(YY) - 4.2; WW = np.concatenate(WW); T = cKDTree(PP); d, ix = T.query(np.stack([X, Z], -1)); B = ni.gaussian_filter(YY[ix], 10); w = ni.gaussian_filter(WW[ix], 3); d = d + fbm(X, Z, 34) * 5; g += fbm(X, Z, 60) * 1.0 + fbm(X, Z, 14) * .3; g = np.where(d < 420, np.maximum(g, B + 3.6), g); k = sm(w + 9, w - 1, d); bed = B - 1.7 * np.clip(1 - (d / (w + 1)) ** 2, 0, 1) - .05 + np.clip((d - w) / 9, 0, 1) * 2.0; g = g * (1 - k) + np.minimum(g, bed) * k
    # ---- railway: its bed, cuttings and banks ----
    T = cKDTree(trk); d, ix = T.query(np.stack([X, Z], -1)); tn = np.gradient(trk, axis=0); tn /= np.hypot(*tn.T)[:, None]; dx, dz = X - trk[ix, 0], Z - trk[ix, 1]; n = -(dx * tn[ix, 1] - dz * tn[ix, 0]); n = np.where(np.abs(d - np.abs(n)) < 3, n, np.sign(n + 1e-9) * d); s = ix * 4. + dx * tn[ix, 0] + dz * tn[ix, 1]  # n > 0: right-hand side going up the line
    n = -n; y = np.interp(s, np.arange(len(trk)) * 4., ty) - .45; meta["trk"] = [[round(float(a), 2), round(float(b), 2), round(float(c), 2)] for (a, b), c in zip(trk, ty)]
    if name != "sea":
        lo, hi = -5.2, 5.2
        if name == "gm": yd = sm(st0 := 2950, 3010, s) * sm(3420, 3360, s) if False else 0
        on = np.ones(s.shape)
        for k in ("br", "br2"):
            if k in extra: a, b = extra[k]; on *= 1 - sm(a - 3, a + 1, s) * sm(b + 3, b - 1, s)
        dd = np.maximum(np.abs(n) - 4.6, 0)
        if name == "gm":  # station yard: level ground on both sides
            i = int(np.argmin(np.hypot(*(trk - np.array([0., 0.])).T))); meta["st"] = i * 4.; q = sm(150, 90, np.abs(s - i * 4.)); dd = np.minimum(dd, np.where((n > -34) & (n < 14), 0, np.minimum(np.abs(n + 34), np.abs(n - 14))) + (1 - q) * 400)
            i = int(np.argmin(np.hypot(*(trk - np.array(W(4.8794, 101.9668))).T))); meta["st2"] = i * 4.
        lim = dd * .62; f = np.clip(g, y - lim, y + lim); k = sm(75, 30, dd) * on; g = g * (1 - k) + f * k; g = np.where((dd < 3.9) & (on > .5), y, g)
    # ---- rock wall: ground behind the wall is lifted, the wall itself is a mesh (assets/karst.js) ----
    if name == "gm":
        ring = [geo(e) for e in js("gmw") if e["id"] == 908334892][0]; a = [i for i, p in enumerate(ring) if p[1] > 535][-1]; west = dense([(150, -70)] + [p for p in ring[1:21]], 2.); ew = even([(182, -60)] + [(-0 + p[0], p[1]) for p in ring[2:20]] + [(-60, 545), (-20, 520)], 2.); wall = ew
        dem = sample("14", X, Z, .9)
    if name == "tb":
        sA, sB = extra["br"][0] - 70, extra["br2"][1] + 25; ss_ = np.arange(sA, sB, 2.); px = np.stack([np.interp(ss_, np.arange(len(trk)) * 4., trk[:, i]) for i in (0, 1)], 1); tt = np.gradient(px, axis=0); tt /= np.hypot(*tt.T)[:, None]; off = 4.6 + 1.2 * np.sin(ss_ / 31.) + .9 * np.sin(ss_ / 13. + 1); e = np.minimum(ss_ - sA, sB - ss_); off = off + 16 * sm(26, 0, e); wall = even(np.stack([px[:, 0] - tt[:, 1] * off, px[:, 1] + tt[:, 0] * off], 1)[::-1], 2.); dem = sample("14", X, Z, .6)
    if wall is not None:
        Tw = cKDTree(wall); dw, iw = Tw.query(np.stack([X, Z], -1)); tw = np.gradient(wall, axis=0); tw /= np.hypot(*tw.T)[:, None]; tw = np.stack([ni.gaussian_filter1d(tw[:, i], 3) for i in (0, 1)], 1); side = -((X - wall[iw, 0]) * -tw[iw, 1] + (Z - wall[iw, 1]) * tw[iw, 0]) * (1 if name == "gm" else 1)
        meta_side = float(np.median(np.sign(side[(dw < 60) & (dw > 10) & (dem > np.median(dem[dw < 60]))]))); side = side * meta_side; inside = np.where(side > 0, dw, -dw); L = len(wall); iN = iw
        # the elevation data smears the wall into a slope: bring the ground in front of it down to the level of the railway, with a little broken rock at the foot
        we = np.clip(np.minimum(iN, L - 1 - iN) * 2. / 50, 0, 1); yt = np.interp(s, np.arange(len(trk)) * 4., ty)
        if name == "gm": cap = yt + .4 + .035 * np.maximum(np.abs(n) - 14, 0) + (3.5 + 5 * np.clip(.5 + fbm(X, Z, 40) * 1.6, 0, 1)) * sm(-34, -1, inside); wf = sm(-190, -120, inside) * (inside < 14) * we
        else: cap = WL + .6 + (47.5 - WL - .6) * sm(0, 1, np.clip(do / np.maximum(do + np.maximum(-inside, 0) * .75, 1), 0, 1)) + fbm(X, Z, 12) * 1.6 * sm(3, 12, do); wf = sm(-80, -50, inside) * (inside < 14) * we * (do > 0)
        g = g * (1 - wf) + np.minimum(g, cap) * wf
        top = np.zeros(L); base = np.zeros(L)
        for i in range(L):
            nx_, nz_ = -(-tw[i, 1]) * meta_side, -tw[i, 0] * meta_side; q = np.arange(8, 76, 4); hx, hz = wall[i, 0] + nx_ * q, wall[i, 1] + nz_ * q; h = ni.map_coordinates(dem, [(hz - Z0) / 4, (hx - X0) / 4], order=1); top[i] = np.max(h - np.clip(q - 40, 0, 99) * .5); q2 = np.array([1., 3.]); base[i] = np.min(ni.map_coordinates(g, [(wall[i, 1] - nz_ * q2 - Z0) / 4, (wall[i, 0] - nx_ * q2 - X0) / 4], order=1))
        e = np.minimum(np.arange(L), L - 1 - np.arange(L)) * 2.; top = ni.gaussian_filter1d(ni.maximum_filter1d(top, 9), 5)
        if name == "tb": top = np.minimum(np.maximum(top, 78 + 9 * np.sin(np.arange(L) / 17.)), 96)
        top = base + (top - base) * sm(-4, 44, e) + 0
        tI = top[iN]; ins = inside; lift = tI + np.clip(ins - 14, 0, 40) * (.12 if name == "gm" else .3); k = sm(120, 40, ins); keep = np.maximum(dem if name == "gm" else g, 0); hill = np.where(ins > 40, np.maximum(keep, lift * k + keep * (1 - k)), lift); hill = hill + fbm(X, Z, 22) * 5 * sm(14, 40, ins); valid = (iN > 1) & (iN < L - 2); g = np.where((ins > 12.5) & valid & (ins < 140), np.where(ins < 120, hill, np.maximum(g, hill * (1 - sm(100, 140, ins)) + g * sm(100, 140, ins))), np.where((ins > -6) & (ins <= 12.5) & valid, np.minimum(g, base[iN] + 1.), g)); 
        meta["wall"] = [[round(float(a), 2), round(float(b), 2), round(float(c), 2), round(float(d_), 2)] for (a, b), c, d_ in zip(wall, base, top)]; meta["wside"] = meta_side
        # broken rock and earth at the foot
        if name == "gm": g = g
    meta.update(extra)
    def save(nm, g, x0, z0, st, k): np.clip(np.round(g / k), -32000, 32000).astype("<i2").tofile(f"{O}/{nm}.bin"); meta[nm] = dict(nx=g.shape[1], nz=g.shape[0], x0=x0, z0=z0, step=st, k=k); print(name, nm, g.shape, g.min().round(1), g.max().round(1))
    save("a", g, X0, Z0, 4, .02); save("b", B, X0, Z0, 4, .02); save("n", np.clip(n, -900, 900), X0, Z0, 4, .05); save("s", s, X0, Z0, 4, .25)
    if name != "sea":
        XM, ZM = np.meshgrid(np.arange(-7500, 7501, 25.), np.arange(-7500, 7501, 25.)); gm = sample("14", XM, ZM, 2.); lim = 4800; far1 = np.maximum(np.abs(XM), np.abs(ZM)) > lim; gm = np.where(far1, sample("12", XM, ZM, .8), gm); inA = (XM >= X0) & (XM <= X0 + 4 * (NX - 1)) & (ZM >= Z0) & (ZM <= Z0 + 4 * (NZ - 1)); gm = np.where(inA, ni.map_coordinates(g, [(ZM - Z0) / 4, (XM - X0) / 4], order=1, mode="nearest"), gm); save("mid", gm, -7500, -7500, 25, .05)
        XF, ZF = np.meshgrid(np.arange(-60000, 60001, 250.), np.arange(-60000, 60001, 250.)); save("far", np.maximum(sample("10", XF, ZF, .8), 2.), -60000, -60000, 250, .1)
    else:
        XM, ZM = np.meshgrid(np.arange(-7500, 7501, 25.), np.arange(-7500, 7501, 25.)); gm = np.where(ZM < -20, 3. + fbm(XM, ZM, 400) * 3 * sm(-100, -900, ZM), -6.); inA = (np.abs(XM) <= 900) & (np.abs(ZM) <= 900); gm = np.where(inA, ni.map_coordinates(g, [(ZM - Z0) / 4, (XM - X0) / 4], order=1, mode="nearest"), gm); save("mid", gm, -7500, -7500, 25, .05); XF, ZF = np.meshgrid(np.arange(-60000, 60001, 250.), np.arange(-60000, 60001, 250.)); hill = np.maximum(0, -ZF - 14000) / 60; save("far", np.where(ZF < -20, 4 + hill * np.clip(.6 + fbm(XF, ZF, 9000) * 1.5, 0, 2), -8.), -60000, -60000, 250, .1)
    # ---- plan picture over the inner grid: R roads, G built-up ground, B open fields ----
    wd, hd = (NX - 1) * 4, (NZ - 1) * 4; sc = 1024 / wd; H = int(hd * sc); q = lambda p: [((x - X0) * sc, (z - Z0) * sc) for x, z in p]; ch = [Image.new("L", (1024, H), 0) for _ in range(3)]; dr = [ImageDraw.Draw(c_) for c_ in ch]; WD = dict(motorway=15, trunk=10, primary=9.5, secondary=9, tertiary=8, unclassified=7, residential=6, service=4.5, living_street=5, trunk_link=6, primary_link=6)
    if name == "gm":
        for e in js("gmr"):
            p = geo(e); w = WD.get(e["tags"]["highway"], 6)
            if w > 5: dr[0].line(q(p), fill=255, width=max(2, int(w * sc)), joint="curve"); roads.append((p, w))
        for e in js("gmb"):
            p = geo(e); p = p[:-1] if p[0] == p[-1] else p
            if len(p) < 3: continue
            a = np.array(p); ar = abs(np.sum(a[:, 0] * np.roll(a[:, 1], -1) - a[:, 1] * np.roll(a[:, 0], -1))) / 2; c_ = a.mean(0)
            if ar < 30 or not (X0 < c_[0] < X0 + wd and Z0 < c_[1] < Z0 + hd): continue
            dr[1].line(q(p + p[:1]), fill=255, width=int(9 * sc)); dr[1].polygon(q(p), fill=255); bl.append(dict(a=round(ar), p=[[round(x, 1), round(z, 1)] for x, z in p]))
    if field:
        for f in field: dr[2].polygon(q(f), fill=255)
    ch[1] = ch[1].filter(ImageFilter.GaussianBlur(4 * sc)); ch[2] = ch[2].filter(ImageFilter.GaussianBlur(6 * sc)); Image.merge("RGB", ch).save(f"{O}/plan.png", optimize=True); meta["plan"] = [X0, Z0, wd, hd]
    json.dump(bl, open(f"{O}/bld.json", "w"), separators=(",", ":")); json.dump([[[round(x, 1), round(z, 1)] for x, z in p] + [[w, 0]] for p, w in roads if any(X0 < x < X0 + wd and Z0 < z < Z0 + hd for x, z in p)], open(f"{O}/road.json", "w"), separators=(",", ":")); json.dump(meta, open(f"{O}/meta.json", "w"), separators=(",", ":")); print(name, "track", len(trk) * 4, {k: meta[k] for k in ("st", "st2", "br", "br2", "wside") if k in meta}, "houses", len(bl), "roads", len(roads))
    gy, gx = np.gradient(g, 4); v = np.clip(.55 + (-gx - gy) * .9, 0, 1)[..., None] * np.stack([.6 + .4 * np.clip((g - g.min()) / 120, 0, 1), np.full(g.shape, .85), np.full(g.shape, .6)], -1); v[g < B] = (.2, .45, .9); v[np.abs(n) < 4] = (1, .2, .1); v[(np.abs(n) < 4) & (np.abs(s % 200) < 6)] = (1, 1, 0); Image.fromarray((np.clip(v, 0, 1) * 255).astype("u1")).save(f"{S}/pa_{name}.png")
for k in sys.argv[2:] or list(P): site(k)
