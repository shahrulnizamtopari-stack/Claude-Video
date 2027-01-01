#!/usr/bin/env python3
"""Relief map of Malaya and the South China Sea -> assets/geo/map/. Unit = 1 km, x east, z south, centre 5.5 N 104 E. Heights: public elevation tiles.
usage: python3 -I tools/map.py folder_with_map8.npz_and_map.npz"""
import sys, os, json, math, numpy as np
from scipy import ndimage as ni
from PIL import Image
S = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "geo", "map"); os.makedirs(O, exist_ok=True)
LA, LO = 5.5, 104.; KZ = 110.574; KX = math.cos(math.radians(LA)) * 111.32
def load(f): d = np.load(f"{S}/{f}.npz"); H = d["h"].astype(float); return dict(H=np.where(H < -400, -400, H), n=2 ** int(d["z"]), x0=int(d["x0"]), y0=int(d["y0"]))
A, B = load("map8"), load("map")
def samp(X, Z, d, f=lambda h: h): la = np.radians(LA - Z / KZ); lo = LO + X / KX; return ni.map_coordinates(f(d["H"]), [((1 - np.arcsinh(np.tan(la)) / math.pi) / 2 * d["n"] - d["y0"]) * 256 - .5, ((lo + 180) / 360 * d["n"] - d["x0"]) * 256 - .5], order=1, mode="nearest")
x0, x1, z0, z1 = -550., 600., -670., 540.; px = .6; w, h = int((x1 - x0) / px), int((z1 - z0) / px); X, Z = np.meshgrid(x0 + (np.arange(w) + .5) * px, z0 + (np.arange(h) + .5) * px)
k = np.clip((LO + X / KX - 105.1) / .25, 0, 1); mix = lambda f: samp(X, Z, A, f) * (1 - k) + samp(X, Z, B, f) * k
g = mix(lambda h: h); land = ni.gaussian_filter((mix(lambda h: (h > .5).astype(float)) > .5).astype(float), .5); lb, n = ni.label(land > .5); sz = ni.sum(land > .5, lb, range(n + 1)); land = land * (sz > 12)[lb]; lk, n = ni.label(land < .5); sz = ni.sum(land < .5, lk, range(n + 1)); hole = (sz < 6000)[lk] & (land < .5); land = np.clip(np.maximum(land, ni.gaussian_filter(hole.astype(float), .4)), 0, 1)
e = np.where(land > .5, np.maximum(g, 0) + 6, 0); e = ni.gaussian_filter(e, .6); EX = .0075
gy, gx = np.gradient(e * EX, px); sea = np.clip(ni.distance_transform_edt(land < .5) * px / 60, 0, 1); cd = np.clip(ni.distance_transform_edt(land > .5) * px / 40, 0, 1)
u8 = lambda a: np.clip(np.round(a), 0, 255).astype("u1"); Image.fromarray(np.stack([u8(128 + gx * 60), u8(128 + gy * 60), u8(np.sqrt(np.clip(e / 2400, 0, 1)) * 255)], -1)).save(f"{O}/rel.png"); Image.fromarray(np.stack([u8(land * 255), u8(np.sqrt(sea) * 255), u8(np.sqrt(cd) * 255)], -1)).save(f"{O}/sea.png")
st = 2.4; nx, nz = int((x1 - x0) / st) + 1, int((z1 - z0) / st) + 1; XX, ZZ = np.meshgrid(x0 + np.arange(nx) * st, z0 + np.arange(nz) * st); hh = ni.map_coordinates(ni.gaussian_filter(e, 1.3) * EX, [(ZZ - z0) / px - .5, (XX - x0) / px - .5], order=1, mode="nearest"); np.round(hh * 1000).astype("<i2").tofile(f"{O}/h.bin")
json.dump(dict(x0=x0, x1=x1, z0=z0, z1=z1, step=st, nx=nx, nz=nz, la=LA, lo=LO, kx=KX, kz=KZ), open(f"{O}/map.json", "w"))
