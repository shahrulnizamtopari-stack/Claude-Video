"""geo.py - projection, shapes and region masks for the Siam episode (cached in cache/).

Two texture levels share one projection (LAEA centred on 101.5E 12N):
  coarse: mainland South-East Asia at 0.75 km/px
  fine:   the Chao Phraya from Paknam to Bangkok at 0.03 km/px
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

LON0, LAT0 = 101.5, 12.0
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

COARSE = Level("coarse", (86.0, -6.0, 118.0, 29.0), 0.75)
FINE = Level("fine", (100.25, 13.35, 100.85, 13.95), 0.03)        # Chao Phraya mouth (Paknam) to Bangkok

RES, X0, X1, Y0, Y1, W, H = COARSE.res, COARSE.X0, COARSE.X1, COARSE.Y0, COARSE.Y1, COARSE.W, COARSE.H
LONLAT_BOX = COARSE.box
def km2px(x, y): return COARSE.km2px(x, y)
def ll2px(lon, lat): return COARSE.ll2px(lon, lat)

# ------------------------------------------------------------------ places (lon, lat)
BANGKOK = (100.4935, 13.7510)     # Grand Palace
PAKNAM = (100.585, 13.545)        # Paknam fort, mouth of the Chao Phraya
ANGKOR = (103.867, 13.412)
VIENTIANE = (102.63, 17.97)
LUANG_PRABANG = (102.135, 19.885)
SAIGON = (106.70, 10.78)
RANGOON = (96.16, 16.80)
ALOR_SETAR = (100.37, 6.12)
KOTA_BHARU = (102.24, 6.13)
PATANI = (101.25, 6.87)
KL = (101.69, 3.14)

# lower Chao Phraya, hand drawn (Natural Earth is too coarse here)
RIVERS = {
    "riv_chao": [[(100.52, 14.20), (100.515, 14.05), (100.50, 13.95), (100.50, 13.90), (100.494, 13.86), (100.505, 13.82),
                  (100.497, 13.79), (100.489, 13.765), (100.491, 13.745), (100.502, 13.725), (100.522, 13.708), (100.548, 13.711),
                  (100.572, 13.703), (100.586, 13.686), (100.578, 13.666), (100.557, 13.659), (100.556, 13.642),
                  (100.570, 13.622), (100.583, 13.600), (100.590, 13.575), (100.586, 13.552), (100.584, 13.525)]],
}
RIVER_W = {"riv_chao": 0.35}
URBAN = [(100.42, 13.70), (100.45, 13.80), (100.50, 13.85), (100.58, 13.84), (100.64, 13.78), (100.65, 13.70),
         (100.60, 13.64), (100.52, 13.65), (100.46, 13.66)]
BIG_RIVERS = ("Mekong", "Lancang", "Chao Phraya", "Ping", "Yom", "Nan", "Salween", "Nu", "Ayeyarwady", "Irrawaddy Delta",
              "Tonle Sap", "Mun", "Chi", "Pahang", "Hong", "Sittong", "Chindwin", "Mae Klong", "Srepok", "Kong", "Ou")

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
    C = {p["ADM0_A3"]: g for p, g in _load("ne_10m_admin_0_countries.geojson")}
    S = {}
    for p, g in _load("ne_10m_admin_1_states_provinces.geojson", lambda p: p.get("admin") in ("Malaysia", "Thailand", "Laos", "Cambodia")):
        S[(p["admin"], p["name"])] = g
    st = lambda a, *ns: unary_union([S[(a, n)] for n in ns])
    champ = S[("Laos", "Champasak")]
    champ_w = champ.intersection(box(100, 13, 105.83, 16))                     # Champasak west of the Mekong (approx.)
    west = unary_union([S[("Laos", "Xaignabouri")], champ_w])                    # 1904
    east = C["LAO"].difference(west.buffer(0.01))                                # 1893
    cam07 = st("Cambodia", "Batdâmbâng", "Krong Pailin", "Bântéay Méanchey", "Siemréab", "Otdar Mean Chey")   # 1907
    m4 = st("Malaysia", "Kedah", "Perlis", "Kelantan", "Terengganu")             # 1909
    m = {}
    m["land"] = _raster(land, COARSE)
    m["lakes"] = _raster(lakes, COARSE)
    m["thailand"] = _raster(C["THA"], COARSE)
    m["laos"] = _raster(C["LAO"], COARSE)
    m["east_bank"] = _raster(east, COARSE)
    m["west_bank"] = _raster(west, COARSE)
    m["cambodia"] = _raster(C["KHM"], COARSE)
    m["cam1907"] = _raster(cam07, COARSE)
    m["malay4"] = _raster(m4, COARSE)
    for n in ("Kedah", "Perlis", "Kelantan", "Terengganu"):
        m[n.lower()] = _raster(S[("Malaysia", n)], COARSE)
    m["patani"] = _raster(st("Thailand", "Pattani", "Yala", "Narathiwat", "Satun"), COARSE)
    m["malaysia"] = _raster(C["MYS"], COARSE)
    m["peninsula"] = _raster(C["MYS"].intersection(box(98, 0, 105, 8)), COARSE)
    m["malaya_brit"] = _raster(unary_union([C["MYS"].intersection(box(98, 0, 105, 8)), C["SGP"]]).difference(m4.buffer(0.01)), COARSE)
    m["burma"] = _raster(C["MMR"], COARSE)
    m["indochina"] = _raster(unary_union([C["VNM"], C["KHM"]]).difference(cam07.buffer(0.01)), COARSE)
    m["vietnam"] = _raster(C["VNM"], COARSE)
    m["siam_old"] = _raster(unary_union([C["THA"], C["LAO"], cam07, m4]), COARSE)
    m["lost"] = _raster(unary_union([C["LAO"], cam07, m4]), COARSE)
    m["menam"] = _raster(Polygon([(99.0, 19.6), (100.3, 19.9), (101.2, 18.6), (101.3, 16.8), (101.4, 15.0), (101.3, 13.9),
                                  (100.9, 13.3), (100.3, 13.2), (99.8, 13.5), (99.4, 14.6), (99.0, 16.0), (98.7, 17.6), (98.6, 18.8)]), COARSE)
    for p, gm in _load("ne_10m_rivers_lake_centerlines.geojson"):
        if p.get("name") in BIG_RIVERS:
            key = "riv_mekong" if p["name"] in ("Mekong", "Lancang") else ("riv_chao_up" if p["name"] in ("Chao Phraya", "Ping", "Yom", "Nan") else "rivers_far")
            for cs in _line_coords(gm):
                if p["name"] == "Chao Phraya": cs = [c for c in cs if c[1] > 14.15]       # lower course is hand drawn
                if len(cs) > 1: _river_vec(cs, 2.2 if key == "riv_mekong" else 1.5, key)
    for k, lines in RIVERS.items():
        for cs in lines: _river_vec(cs, RIVER_W[k], k)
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
    m = {}
    m["land"] = _raster(land, FINE)
    m["lakes"] = np.zeros_like(m["land"])
    m["urban"] = _raster(Polygon(URBAN), FINE)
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
    P = _smooth(cs, n=40 if key == "riv_chao" else 3, wiggle=0.0015 if key == "riv_chao" else 0.0, seed=len(cs))
    x, y = ll2km(P[:, 0], P[:, 1])
    VEC.setdefault(key, []).append((np.stack([x, y], 1), w_km))

def _dashed(cs, dash_km=14.0, gap_km=10.0):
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
