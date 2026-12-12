"""geo.py - projection, shapes and region masks for the KL episode (cached in cache/).

Two texture levels share one projection (LAEA centred on KL):
  coarse: South-East Asia at 0.45 km/px (space dive, Peninsula pull-out)
  fine:   the Klang Valley at 0.02 km/px (Ampang, the confluence, the river)
Vectors (rivers, borders) are kept in km so they stay crisp at any zoom.
"""
import json, os, pickle
import numpy as np, cv2
from pyproj import Transformer
from shapely.geometry import shape, box, Polygon
from shapely.ops import unary_union, transform as shp_transform

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
CACHE = os.path.join(HERE, "cache")
os.makedirs(CACHE, exist_ok=True)

LON0, LAT0 = 101.7, 3.15
_fwd = Transformer.from_crs("EPSG:4326", f"+proj=laea +lat_0={LAT0} +lon_0={LON0} +units=km", always_xy=True)
_inv = Transformer.from_crs(f"+proj=laea +lat_0={LAT0} +lon_0={LON0} +units=km", "EPSG:4326", always_xy=True)

def ll2km(lon, lat):
    return _fwd.transform(lon, lat)

def km2ll(x, y):
    return _inv.transform(x, y)

def _proj_geom(g):
    return shp_transform(lambda x, y, z=None: _fwd.transform(x, y), g)

class Level:
    def __init__(self, name, box_ll, res):
        self.name, self.box, self.res = name, box_ll, res
        xs, ys = [], []
        for lon in np.linspace(box_ll[0], box_ll[2], 30):
            for lat in (box_ll[1], box_ll[3]):
                x, y = ll2km(lon, lat); xs.append(x); ys.append(y)
        for lat in np.linspace(box_ll[1], box_ll[3], 30):
            for lon in (box_ll[0], box_ll[2]):
                x, y = ll2km(lon, lat); xs.append(x); ys.append(y)
        self.X0, self.X1, self.Y0, self.Y1 = min(xs), max(xs), min(ys), max(ys)
        self.W = int((self.X1 - self.X0) / res); self.H = int((self.Y1 - self.Y0) / res)
        self.A = np.array([[res, 0, self.X0], [0, -res, self.Y1], [0, 0, 1.0]])   # tex px -> plane km

    def km2px(self, x, y):
        return (np.asarray(x) - self.X0) / self.res, (self.Y1 - np.asarray(y)) / self.res

    def ll2px(self, lon, lat):
        return self.km2px(*ll2km(lon, lat))

COARSE = Level("coarse", (91.0, -8.0, 113.0, 14.0), 0.45)
FINE = Level("fine", (101.15, 2.78, 102.02, 3.47), 0.02)

# module-level names for the coarse level (texture.py / render.py use them)
RES, X0, X1, Y0, Y1, W, H = COARSE.res, COARSE.X0, COARSE.X1, COARSE.Y0, COARSE.Y1, COARSE.W, COARSE.H
LONLAT_BOX = COARSE.box
def km2px(x, y): return COARSE.km2px(x, y)
def ll2px(lon, lat): return COARSE.ll2px(lon, lat)

# ------------------------------------------------------------------ places (lon, lat)
KUALA = (101.6955, 3.1490)      # Klang-Gombak confluence (Masjid Jamek)
AMPANG = (101.762, 3.151)       # old Ampang tin field
KLANG = (101.447, 3.043)        # Klang town (Raja Abdullah's seat)
MOUTH = (101.335, 3.000)        # mouth of the Klang river
KL_TODAY = (101.69, 3.14)

# hand-drawn river courses (Natural Earth has nothing at this scale)
RIVERS = {
    "riv_klang": [[MOUTH, (101.37, 3.012), (101.41, 3.030), KLANG, (101.48, 3.052), (101.515, 3.045), (101.545, 3.035),
                   (101.575, 3.045), (101.60, 3.065), (101.625, 3.080), (101.650, 3.090), (101.668, 3.103), (101.678, 3.117),
                   (101.688, 3.131), (101.694, 3.142), KUALA, (101.700, 3.158), (101.706, 3.170), (101.716, 3.185),
                   (101.728, 3.198), (101.742, 3.212), (101.752, 3.226), (101.758, 3.240), (101.770, 3.262)]],
    "riv_gombak": [[KUALA, (101.694, 3.158), (101.692, 3.170), (101.691, 3.184), (101.694, 3.198), (101.700, 3.212),
                    (101.708, 3.228), (101.716, 3.244), (101.724, 3.262), (101.735, 3.282), (101.748, 3.302), (101.760, 3.322)]],
    "riv_ampang": [[(101.712, 3.168), (101.726, 3.163), (101.740, 3.158), (101.752, 3.155), (101.766, 3.152), (101.782, 3.150)]],
    "riv_other": [[(101.52, 3.40), (101.50, 3.34), (101.47, 3.28), (101.43, 3.22), (101.38, 3.16), (101.33, 3.10), (101.29, 3.06)],   # Sg. Buloh-ish
                  [(101.80, 3.05), (101.76, 2.99), (101.73, 2.93), (101.69, 2.88), (101.66, 2.84)],                                    # Sg. Langat headwaters
                  [(101.58, 2.82), (101.52, 2.84), (101.46, 2.85), (101.40, 2.86), (101.35, 2.85)]],                                   # Sg. Langat lower
}
RIVER_W = {"riv_klang": 0.18, "riv_gombak": 0.12, "riv_ampang": 0.06, "riv_other": 0.12}

# Klang Valley built-up area today (rough outline; ragged with noise in texture.py)
URBAN = [(101.38, 3.02), (101.41, 3.09), (101.48, 3.12), (101.55, 3.16), (101.59, 3.21), (101.64, 3.25), (101.69, 3.28),
         (101.73, 3.26), (101.77, 3.21), (101.79, 3.16), (101.78, 3.08), (101.75, 3.01), (101.72, 2.94), (101.68, 2.90),
         (101.63, 2.91), (101.58, 2.95), (101.52, 2.99), (101.45, 2.99)]

def _load(name, keyf=None, clip_box=None):
    with open(os.path.join(DATA, name)) as f:
        fc = json.load(f)
    clip = box(*(clip_box or COARSE.box))
    out = []
    for ft in fc["features"]:
        p = ft["properties"]
        if keyf and not keyf(p):
            continue
        g = shape(ft["geometry"])
        if not g.intersects(clip):
            continue
        out.append((p, g.intersection(clip)))
    return out

def _raster(geom, lev, val=255):
    m = np.zeros((lev.H, lev.W), np.uint8)
    if geom is None or geom.is_empty:
        return m
    g = _proj_geom(geom)
    polys = [g] if isinstance(g, Polygon) else list(getattr(g, "geoms", []))
    for p in polys:
        if not isinstance(p, Polygon) or p.is_empty:
            continue
        ext = np.array(p.exterior.coords)
        px = np.stack(lev.km2px(ext[:, 0], ext[:, 1]), 1)
        cv2.fillPoly(m, [np.round(px * 16).astype(np.int32)], val, cv2.LINE_AA, shift=4)
        for r in p.interiors:
            a = np.array(r.coords)
            px = np.stack(lev.km2px(a[:, 0], a[:, 1]), 1)
            cv2.fillPoly(m, [np.round(px * 16).astype(np.int32)], 0, cv2.LINE_AA, shift=4)
    return m

VEC = {}

def build():
    """coarse masks (dict of uint8 arrays); fine masks are in build_fine()"""
    path = os.path.join(CACHE, "masks.npz")
    if os.path.exists(path):
        return dict(np.load(path))
    land = unary_union([g for _, g in _load("ne_10m_land.geojson")])
    lakes = unary_union([g for _, g in _load("ne_10m_lakes.geojson")])
    countries = {p["ADM0_A3"]: g for p, g in _load("ne_10m_admin_0_countries.geojson")}
    states = {p["name"]: g for p, g in _load("ne_10m_admin_1_states_provinces.geojson", lambda p: p.get("admin") == "Malaysia")}
    m = {}
    m["land"] = _raster(land, COARSE)
    m["lakes"] = _raster(lakes, COARSE)
    m["malaysia"] = _raster(countries["MYS"], COARSE)
    m["peninsula"] = _raster(countries["MYS"].intersection(box(98, 0, 105, 8)), COARSE)
    m["selangor"] = _raster(states["Selangor"], COARSE)
    m["wpkl"] = _raster(states["Kuala Lumpur"], COARSE)
    # vectors: rivers + dashed land borders
    for k, lines in RIVERS.items():
        for cs in lines: _river_vec(cs, RIVER_W[k], k)
    for p, gm in _load("ne_10m_rivers_lake_centerlines.geojson"):
        if p.get("name") in ("Pahang", "Perak", "Kelantan", "Musi", "Batang Hari", "Kampar", "Rokan", "Siak"):
            for cs in _line_coords(gm): _river_vec(cs, 1.4, "rivers_far")
    for p, gm in _load("ne_10m_admin_0_boundary_lines_land.geojson"):
        for cs in _line_coords(gm): _dashed(cs)
    np.savez_compressed(path, **m)
    pickle.dump(VEC, open(os.path.join(CACHE, "vec.pkl"), "wb"))
    return m

def build_fine():
    path = os.path.join(CACHE, "masks_fine.npz")
    if os.path.exists(path):
        return dict(np.load(path))
    fb = FINE.box
    land = unary_union([g for _, g in _load("ne_10m_land.geojson", clip_box=fb)])
    states = {p["name"]: g for p, g in _load("ne_10m_admin_1_states_provinces.geojson", lambda p: p.get("admin") == "Malaysia", clip_box=fb)}
    m = {}
    m["land"] = _raster(land, FINE)
    m["lakes"] = np.zeros_like(m["land"])
    m["selangor"] = _raster(states["Selangor"], FINE)
    m["wpkl"] = _raster(states["Kuala Lumpur"], FINE)
    m["urban"] = _raster(Polygon(URBAN), FINE)
    # feather: 1 inside, fading to 0 within 5 km of the fine box edge
    f = np.zeros((FINE.H, FINE.W), np.uint8); e = int(5.0 / FINE.res)
    f[e:-e, e:-e] = 255
    m["feather"] = cv2.GaussianBlur(f, (0, 0), e / 2.5)
    np.savez_compressed(path, **m)
    return m

def _line_coords(g):
    if g.geom_type == "LineString": return [list(g.coords)]
    if g.geom_type == "MultiLineString": return [list(x.coords) for x in g.geoms]
    return []

def _smooth(cs, n=8, wiggle=0.0, seed=0):
    P = np.array(cs, float)
    if len(P) < 2: return P
    out = []
    for i in range(len(P) - 1):
        p0 = P[max(0, i - 1)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-1]); out = np.array(out)
    if wiggle > 0 and len(out) > 3:
        r = np.random.default_rng(seed)
        d = np.gradient(out, axis=0); nrm = np.stack([-d[:, 1], d[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
        s = np.cumsum(np.linalg.norm(np.diff(out, axis=0, prepend=out[:1]), axis=1))
        off = wiggle * (np.sin(s * 260 + r.random() * 6) + 0.35 * np.sin(s * 610 + r.random() * 6))
        out = out + nrm * off[:, None]
    return out

def _river_vec(cs, w_km, key):
    P = _smooth(cs, n=40, wiggle=0.0012 if key.startswith("riv_") else 0.0, seed=len(cs))
    x, y = ll2km(P[:, 0], P[:, 1])
    VEC.setdefault(key, []).append((np.stack([x, y], 1), w_km))

def _dashed(cs, dash_km=7.0, gap_km=5.0):
    P = np.array(cs, float)
    x, y = ll2km(P[:, 0], P[:, 1]); K = np.stack([x, y], 1)
    seg = np.linalg.norm(np.diff(K, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] <= 0: return
    ts = np.arange(0, s[-1], 0.5)
    pts = np.stack([np.interp(ts, s, K[:, 0]), np.interp(ts, s, K[:, 1])], 1)
    on = (ts % (dash_km + gap_km)) < dash_km
    run = []
    for i in range(len(pts)):
        if on[i]: run.append(pts[i])
        elif run:
            if len(run) > 1: VEC.setdefault("borders", []).append((np.array(run), 0))
            run = []
    if len(run) > 1: VEC.setdefault("borders", []).append((np.array(run), 0))

if __name__ == "__main__":
    import time; t = time.time()
    m = build(); mf = build_fine()
    print("coarse", W, H, "fine", FINE.W, FINE.H, round(time.time() - t, 1), "s")
    for k, v in list(m.items()) + [("F:" + k, v) for k, v in mf.items()]:
        print(k, int((v > 127).sum()))
