#!/usr/bin/env python3
"""Real ground for the film. Heights: public elevation tiles (SRTM, public domain, 'terrarium' set). Map shapes: OpenStreetMap (ODbL).
World metres: x runs along the main straight of the tunnel (Pahang -> Selangor), y up, z to the north-west. usage: terrain.py <work folder with dem/*.npz and o*.json>"""
import sys, os, json, math, numpy as np
from scipy import ndimage as ni
S = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "geo"); os.makedirs(O, exist_ok=True)
KY, KX = 110600.0, 111130.0
IN, B1, B2 = (3.4034, 102.036), (3.4073, 102.0275), (3.1900, 101.8150) # intake end, first bend, second bend: found by fitting the published mountain profile
OUT = (3.1005, 101.8200)
S0 = math.hypot((B1[0]-IN[0])*KY, (B1[1]-IN[1])*KX); d = np.array([(B2[1]-B1[1])*KX, (B2[0]-B1[0])*KY]); LS = np.hypot(*d); d /= LS # east, north
def world(la, lo): e = (np.asarray(lo)-B1[1])*KX; n = (np.asarray(la)-B1[0])*KY; return S0 + e*d[0] + n*d[1], e*d[1]*1 - n*d[0]*1
# x along d; z = d turned so that (x, up, z) is right-handed seen from above with north up: z = right-hand side of travel
def geo(x, z): u = x - S0; e = u*d[0] + z*d[1]; n = u*d[1] - z*d[0]; return B1[0] + n/KY, B1[1] + e/KX
D = {k: np.load(f"{S}/dem/{k}.npz") for k in ("d13", "d10")}
def sample(k, x, z, o=1):
    q = D[k]; la, lo = geo(x, z); n = 2**int(q["z"]); X = ((lo+180)/360*n - q["x0"])*256-.5; r = np.radians(la); Y = ((1-np.arcsinh(np.tan(r))/math.pi)/2*n - q["y0"])*256-.5
    return ni.map_coordinates(q["h"], [Y, X], order=o, mode="nearest")
if __name__ == "__main__":
    M = {"meta": {}}
    def grid(name, k, x0, x1, z0, z1, st, sm=0):
        nx, nz = int((x1-x0)/st)+1, int((z1-z0)/st)+1; X, Z = np.meshgrid(x0+np.arange(nx)*st, z0+np.arange(nz)*st); g = sample(k, X, Z, 3 if k == "d13" else 1)
        if sm: g = ni.gaussian_filter(g, sm)
        np.clip(np.round(g*10), -32000, 32000).astype("<i2").tofile(f"{O}/{name}.bin"); M["meta"][name] = dict(nx=nx, nz=nz, x0=x0, z0=z0, step=st); print(name, g.shape, g.min(), g.max()); return X, Z, g
    grid("near", "d13", -3000, 45000, -5400, 5400, 30, .5); grid("mid", "d13", -20000, 62000, -30000, 30000, 120, .3); grid("far", "d10", -160000, 200000, -170000, 170000, 1000, .4)
    # tunnel line: chainage -> x, z
    P = [world(*p) for p in (IN, B1, B2, OUT)]; M["tunnel"] = [[round(float(a)), round(float(b))] for a, b in P]; print("tunnel", M["tunnel"], "length", sum(math.dist(a, b) for a, b in zip(P[:-1], P[1:])))
    s = np.arange(0, 44601, 50.); cum = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(P[:-1], P[1:])])]; tx = np.interp(s, cum, [p[0] for p in P]); tz = np.interp(s, cum, [p[1] for p in P]); h = sample("d13", tx, tz); i = h.argmax(); print("peak", h.max(), "at", s[i], "KL", world(3.1578, 101.7117), "Langat2", world(3.0785, 101.794), "pump", world(3.4776, 102.0988))
    json.dump(M, open(f"{O}/meta.json", "w"))
