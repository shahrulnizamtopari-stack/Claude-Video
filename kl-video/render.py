"""render.py - 3D camera over the flat map + all overlays. Used for storyboard, preview and final."""
import math, json, os
import numpy as np, cv2, skia
import geo, texture

CFG = json.load(open(os.path.join(geo.HERE, "config.json")))
FONT = skia.Typeface.MakeFromFile(CFG["font"])
FONT_B = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-Bold.otf")

TEX = texture.build()
M = geo.build()
RGB = TEX["rgb"]; HILL = TEX["hill"]; CLOUDS = TEX["clouds"]; DETAIL = TEX["detail"]
import pickle
VEC = pickle.load(open(os.path.join(geo.CACHE, "vec.pkl"), "rb"))
DLAND = TEX["dland"]
MASK = {k: v for k, v in M.items()}
MASK["selangor_old"] = np.maximum(M["selangor"], M["wpkl"])          # Selangor before KL became a Federal Territory

def _crowns():
    r = np.random.default_rng(17); t = np.zeros((512, 512), np.float32)
    for _ in range(9000):
        x, y = r.integers(0, 512, 2); rad = int(r.integers(3, 8)); v = float(r.uniform(0.5, 1.0))
        for dx in (-512, 0, 512):
            for dy in (-512, 0, 512):
                cv2.circle(t, (int(x) + dx, int(y) + dy), rad, v, -1, cv2.LINE_AA)
    T3 = np.tile(t, (3, 3))
    T3 = cv2.GaussianBlur(T3, (0, 0), 1.6)
    hl = cv2.GaussianBlur(T3, (0, 0), 1.0); sh = np.roll(np.roll(hl, 2, 0), 2, 1)
    v = (T3 * 0.6 + (hl - sh) * 1.4)[512:1024, 512:1024]              # lit from NW, seamless
    v = (v - v.mean()) / (v.std() + 1e-6)
    return np.clip(v * 42 + 128, 0, 255).astype(np.uint8)
CROWNS = _crowns()

# ---- fine level (Klang Valley), with a small pyramid so wide shots don't alias
_TF = texture.build_fine(); _MF = geo.build_fine()
FINE_SRC = dict(rgb=_TF["rgb"], hill=_TF["hill"], city=_TF["city"], urban=_TF["urban"], feather=_MF["feather"],
                land=_MF["land"], selangor=_MF["selangor"], wpkl=_MF["wpkl"])
_PYR = {}
def fine_arr(name, f):
    if (name, f) not in _PYR:
        a = FINE_SRC[name]
        _PYR[(name, f)] = a if f == 1 else cv2.resize(a, (a.shape[1] // f, a.shape[0] // f), interpolation=cv2.INTER_AREA)
    return _PYR[(name, f)]

GOLD = (246, 192, 44); RED = (210, 52, 44); CREAM = (240, 226, 196); SOFTRED = (222, 86, 74)

# --------------------------------------------------------------------------- camera
class Cam:
    def __init__(self, lon, lat, width_km, tilt, heading=0.0, W=360, H=640):
        self.W, self.H = W, H
        self.tilt = tilt
        tx, ty = geo.ll2km(lon, lat)
        f = H / 2 / math.tan(math.radians(20))
        self.K = np.array([[f, 0, W / 2], [0, f, H * 0.5], [0, 0, 1.0]])
        D = f * width_km / W
        t, h = math.radians(tilt), math.radians(heading)
        d = np.array([math.sin(h), math.cos(h), 0.0])
        fwd = math.sin(t) * d + np.array([0, 0, -math.cos(t)])
        C = np.array([tx, ty, 0.0]) - D * fwd
        r = np.cross(fwd, [0, 0, 1.0]); r /= np.linalg.norm(r)
        u = np.cross(r, fwd)
        R = np.stack([r, -u, fwd])
        self.R, self.C, self.D, self.fwd = R, C, D, fwd
        self.Hp = self.K @ np.column_stack([R[:, 0], R[:, 1], -R @ C])   # plane km -> screen
        A = np.array([[geo.RES, 0, geo.X0], [0, -geo.RES, geo.Y1], [0, 0, 1.0]])  # tex px -> plane km
        self.Ht = self.Hp @ A
        self.km_per_px = width_km / W
        self.fine_f = max([f for f in (1, 4, 16) if geo.FINE.res * f <= self.km_per_px * 1.2] or [1])
        Af = geo.FINE.A @ np.diag([self.fine_f, self.fine_f, 1.0])
        self.Htf = self.Hp @ Af
        # is the fine box on screen at all?
        q = np.array([[geo.FINE.X0, geo.FINE.Y0], [geo.FINE.X1, geo.FINE.Y0], [geo.FINE.X0, geo.FINE.Y1], [geo.FINE.X1, geo.FINE.Y1]])
        self.fine_on = width_km < 900

    def warp_fine(self, name, interp=cv2.INTER_LINEAR):
        return cv2.warpPerspective(fine_arr(name, self.fine_f), self.Htf, (self.W, self.H), flags=interp,
                                   borderMode=cv2.BORDER_CONSTANT, borderValue=0)

    def warp2(self, coarse, fine_name=None, border=0):
        """coarse texture blended with the fine Klang Valley texture where it exists"""
        a = self.warp(coarse, border=border)
        if fine_name is None or not self.fine_on:
            return a
        fa = self.warp_fine("feather").astype(np.float32) / 255.0
        if fa.max() <= 0:
            return a
        b = self.warp_fine(fine_name).astype(np.float32)
        if a.ndim == 3: fa = fa[..., None]
        return (a.astype(np.float32) * (1 - fa) + b * fa).astype(a.dtype)

    def warp(self, img, interp=cv2.INTER_LINEAR, border=0, shift=(0, 0)):
        Ht = self.Ht
        if shift != (0, 0):
            Ht = Ht @ np.array([[1, 0, -shift[0]], [0, 1, -shift[1]], [0, 0, 1.0]])
        return cv2.warpPerspective(img, Ht, (self.W, self.H), flags=interp,
                                   borderMode=cv2.BORDER_CONSTANT, borderValue=border)

    def ll(self, lon, lat):
        x, y = geo.ll2km(lon, lat)
        p = self.Hp @ np.array([x, y, 1.0])
        return (p[0] / p[2], p[1] / p[2]) if p[2] > 0 else (None, None)

    def scale_at(self, lon, lat):
        """screen px per km at a ground point (for sizing figures)"""
        x, y = geo.ll2km(lon, lat)
        z = (np.array([x, y, 0.0]) - self.C) @ self.fwd
        return self.K[0, 0] / max(z, 1e-3)

    def depth_maps(self):
        ys, xs = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        Ki = np.linalg.inv(self.K)
        rays = np.stack([xs, ys, np.ones_like(xs)], -1) @ Ki.T @ self.R    # world dirs
        dz = rays[..., 2]
        hit = dz < -1e-4
        t = np.where(hit, -self.C[2] / np.where(hit, dz, -1), 1e9)
        px = self.C[0] + t * rays[..., 0]; py = self.C[1] + t * rays[..., 1]
        z = t * (rays @ self.fwd)
        return hit, z, px, py

def _proj(cam, P):
    q = np.column_stack([P, np.ones(len(P))]) @ cam.Hp.T
    ok = q[:, 2] > 1e-6
    return q[:, :2] / np.where(ok, q[:, 2], 1)[:, None], ok

def vector_layer(cam, river_glow=()):
    arr = np.zeros((cam.H, cam.W, 4), np.uint8)
    s = skia.Surface(arr, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    c = s.getCanvas(); kpp = cam.km_per_px
    def path_of(P):
        q, ok = _proj(cam, P)
        if ok.sum() < 2: return None
        p = skia.Path(); first = True
        for (x, y), o in zip(q, ok):
            if not o or abs(x) > 4000 or abs(y) > 4000: first = True; continue
            if first: p.moveTo(x, y); first = False
            else: p.lineTo(x, y)
        return p
    glow = dict(river_glow)
    for key, lines in VEC.items():
        if key == "borders": continue
        for P, wk in lines:
            p = path_of(P)
            if p is None: continue
            w = float(np.clip(wk / kpp, 0.7, 4.2 if key.startswith("riv_") else 2.6))
            c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                                     StrokeJoin=skia.Paint.kRound_Join, Color=skia.Color(48, 118, 150, 210)))
            k = glow.get(key, 0)
            if k > 0:
                c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w * 3.2, StrokeCap=skia.Paint.kRound_Cap,
                                         Color=skia.Color(90, 190, 235, int(60 * k)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3)))
                c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w * 1.05, StrokeCap=skia.Paint.kRound_Cap,
                                         Color=skia.Color(130, 205, 240, int(190 * k))))
    for P, _ in VEC.get("borders", []):
        p = path_of(P)
        if p is None: continue
        c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.1, StrokeCap=skia.Paint.kRound_Cap,
                                 Color=skia.Color(250, 250, 245, 190)))
    s.flushAndSubmit()
    return arr

# --------------------------------------------------------------------------- map layers
RIVERS_ALL = None
def _mw(cam, name):
    """warp a mask by name (coarse + fine where available) or a raw coarse array"""
    if isinstance(name, str):
        return cam.warp2(MASK[name], name if name in FINE_SRC else None)
    return cam.warp(name)

def compose_map(cam, layers=(), waves=(), glow=None, cloud_t=0.0, empire_ghost=0.0, river_glow=(), today=0.0, fire=None, flood=None):
    base = cam.warp2(RGB, "rgb", border=(200, 220, 235)).astype(np.float32)
    hill = cam.warp2(HILL, "hill", border=128).astype(np.float32)[..., None] / 255.0
    hit, z, px, py = cam.depth_maps()
    if today > 0 and cam.fine_on:                                   # the city of today over the old forest
        ua = (cam.warp_fine("urban").astype(np.float32) * cam.warp_fine("feather") / 65025.0)[..., None] * today
        if ua.max() > 0:
            base = base * (1 - ua) + cam.warp_fine("city").astype(np.float32) * ua

    def paint(mask8, color, alpha):
        nonlocal base
        m = _mw(cam, mask8).astype(np.float32)[..., None] / 255.0 * alpha
        col = np.array(color, np.float32) * (0.62 + 0.76 * hill)
        base = base * (1 - m) + col * m

    for name, color, alpha in layers:
        paint(MASK[name] if isinstance(name, str) else name, color, alpha)

    for name, color, (lon, lat), radius_km, alpha in waves:
        cx, cy = geo.ll2km(lon, lat)
        circ = (((px - cx) ** 2 + (py - cy) ** 2) < radius_km ** 2) & hit
        m = _mw(cam, name).astype(np.float32) / 255.0 * circ
        front = np.clip(1 - np.abs(np.sqrt((px - cx) ** 2 + (py - cy) ** 2) - radius_km) / (cam.km_per_px * 6), 0, 1) * (m > 0)
        col = np.array(color, np.float32) * (0.62 + 0.76 * hill)
        mm = (m * alpha)[..., None]
        base = base * (1 - mm) + col * mm
        base += (front * 70)[..., None] * (m > 0)[..., None]

    # fine land detail for close shots (sampled in ground km, so it stays sharp)
    kpp = cam.km_per_px
    if kpp < 0.9:
        amp = float(np.clip((0.9 - kpp) / 0.6, 0, 1))
        mx = ((px / 0.35) % 512).astype(np.float32); my = ((py / 0.35) % 512).astype(np.float32)
        d = cv2.remap(DETAIL, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)[..., None] / 128 - 1
        lm = cam.warp2(M["land"], "land").astype(np.float32)[..., None] / 255
        base = base * (1 + d * 0.16 * amp * lm)
    if flood is not None:                                            # flood: water spreading out from the river
        (flon, flat), rad, fa = flood
        cx, cy = geo.ll2km(flon, flat)
        d = np.sqrt((px - cx) ** 2 + (py - cy) ** 2)
        wob = np.sin(px * 9.0) * np.sin(py * 7.0) * 0.06
        fm = np.clip((rad - d) / (0.08 + 0.1 * rad) + wob, 0, 1)[..., None] * fa * hit[..., None]
        base = base * (1 - fm * 0.88) + np.array([128, 112, 80], np.float32) * fm * 0.88
        base = base + (np.sin(px * 160) * np.sin(py * 130))[..., None] * 10 * fm
    if fire is not None:                                             # fire: scorched ground + hot glow
        (flon, flat), rad, fa = fire
        cx, cy = geo.ll2km(flon, flat)
        d = np.sqrt((px - cx) ** 2 + (py - cy) ** 2)
        fm = np.clip(1 - d / max(rad, 1e-3), 0, 1)[..., None] * fa * hit[..., None]
        base = base * (1 - fm * 0.7) + np.array([40, 26, 18], np.float32) * fm * 0.7
        base = base + np.array([255, 120, 30], np.float32) * (fm ** 2) * 0.9
    if kpp < 0.06:                                                   # tree crowns, sampled in ground km
        amp = float(np.clip((0.06 - kpp) / 0.035, 0, 1))
        mx = ((px / 0.0045) % 512).astype(np.float32); my = ((py / 0.0045) % 512).astype(np.float32)
        cr = cv2.remap(CROWNS, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)[..., None] / 128 - 1
        lm2 = cam.warp2(M["land"], "land").astype(np.float32)[..., None] / 255
        if today > 0 and cam.fine_on:
            lm2 = lm2 * (1 - (cam.warp_fine("urban").astype(np.float32)[..., None] / 255) * today)
        base = base * (1 + cr * 0.32 * amp * lm2)
    # rivers, glowing rivers and dashed borders as crisp vectors
    vec = vector_layer(cam, river_glow)
    if vec is not None:
        a = vec[..., 3:4].astype(np.float32) / 255
        base = base * (1 - a) + vec[..., :3].astype(np.float32)

    if glow is not None:
        gm, gcol, gstr = glow
        g = _mw(cam, gm)
        edge = cv2.morphologyEx(g, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
        small = cv2.resize(edge, (cam.W // 2, cam.H // 2), interpolation=cv2.INTER_AREA)
        soft = cv2.resize(cv2.GaussianBlur(small, (0, 0), 4), (cam.W, cam.H)).astype(np.float32)[..., None] / 255
        line = edge.astype(np.float32)[..., None] / 255
        base = base + np.array(gcol, np.float32) * soft * 2.2 * gstr
        base = base * (1 - line * 0.9 * gstr) + np.array([255, 250, 225], np.float32) * line * 0.9 * gstr

    # clouds + shadow (drift east slowly)
    wkm = cam.km_per_px * cam.W
    ca = 0.12 + 0.6 * float(np.clip((wkm - 250) / 1400, 0, 1))
    sh = (cloud_t * 28.0, cloud_t * 6.0)
    cs = cam.warp(CLOUDS, shift=(sh[0] + 14, sh[1] + 10)).astype(np.float32)[..., None] / 255
    base *= (1 - cs * 0.35 * ca)
    c = cam.warp(CLOUDS, shift=sh).astype(np.float32)[..., None] / 255
    base = base * (1 - c * ca) + 250 * c * ca

    # atmosphere: fog with distance + sky beyond horizon
    sky = np.array([196, 222, 240], np.float32)
    fog = np.clip((z / cam.D - 1.9) / 2.4, 0, 1) ** 1.5
    fog = np.where(hit, fog, 1.0)
    edge = np.minimum.reduce([px - geo.X0, geo.X1 - px, py - geo.Y0, geo.Y1 - py])
    fog = np.maximum(fog, np.clip(1 - edge / 420.0, 0, 1) ** 1.5)
    fog = cv2.GaussianBlur(fog.astype(np.float32), (0, 0), 3)[..., None]
    base = base * (1 - fog) + sky * fog
    # grade: top haze, vignette, saturation/contrast
    yy = np.linspace(0, 1, cam.H, dtype=np.float32)[:, None, None]
    haze = np.clip(0.08 - yy * 0.4, 0, 1)
    base = base * (1 - haze) + 240 * haze
    xx = np.linspace(-1, 1, cam.W, dtype=np.float32)[None, :, None]
    vig = 1 - 0.2 * np.clip((xx ** 2 + ((yy - 0.5) * 2) ** 2) - 0.35, 0, 1)
    base *= vig
    gray = base.mean(-1, keepdims=True)
    base = gray + (base - gray) * 1.22
    base = (base - 128) * 1.1 + 128
    return np.clip(base, 0, 255).astype(np.uint8)

# --------------------------------------------------------------------------- skia overlay helpers
def font(size, bold=True):
    return skia.Font(FONT if bold else FONT_B, size)

def text_w(t, f):
    return f.measureText(t)

def pill_label(cv, x, y, text, dot=(246, 192, 44), size=12, scale=1.0):
    if x is None or scale <= 0.01:
        return
    cv.c.save(); cv.c.translate(x, y); cv.c.scale(scale, scale); cv.c.translate(-x, -y)
    _pill(cv, x, y, text, dot, size)
    cv.c.restore()

def _pill(cv, x, y, text, dot, size):
    f = font(size, False)
    w = text_w(text, f) + 26; h = size + 12
    x0 = min(max(x - w / 2, 6), cv.W - w - 6); y0 = y - h - 10
    p = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 70), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4))
    cv.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0 + 2, x0 + w, y0 + h + 2), h / 2, h / 2), p)
    cv.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + h), h / 2, h / 2),
                   skia.Paint(AntiAlias=True, Color=skia.Color(20, 24, 32, 215)))
    cv.c.drawCircle(x0 + 10, y0 + h / 2, 4, skia.Paint(AntiAlias=True, Color=skia.Color(*dot)))
    cv.c.drawString(text, x0 + 18, y0 + h / 2 + size * 0.36, f, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    # pin
    cv.c.drawCircle(x, y, 2.5, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))

def ripple(cv, x, y, phase, color=(255, 236, 150)):
    for i in range(3):
        k = (phase + i / 3) % 1.0
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.2,
                       Color=skia.Color(*color, int(230 * (1 - k))))
        cv.c.drawCircle(x, y, 6 + 34 * k, p)
    cv.c.drawCircle(x, y, 4.5, skia.Paint(AntiAlias=True, Color=skia.Color(*color)))

def year_pill(cv, text, prev=None, k=1.0):
    if prev is not None and prev != text and k < 1:
        cv.c.saveLayerAlpha(None, int(255 * (1 - k))); cv.c.translate(0, -14 * k); _year(cv, prev); cv.c.restore()
        cv.c.saveLayerAlpha(None, int(255 * k)); cv.c.translate(0, 14 * (1 - k)); _year(cv, text); cv.c.restore()
    else:
        _year(cv, text)

def _year(cv, text):
    f = font(22)
    w = text_w(text, f) + 36; h = 40
    x0 = (cv.W - w) / 2; y0 = 46
    glow = skia.Paint(AntiAlias=True, Color=skia.Color(255, 196, 60, 150), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10))
    cv.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + h), 20, 20), glow)
    cv.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + h), 20, 20), skia.Paint(AntiAlias=True, Color=skia.Color(26, 22, 14, 235)))
    cv.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + h), 20, 20),
                   skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.5, Color=skia.Color(255, 205, 80)))
    cv.c.drawString(text, x0 + 18, y0 + 28, f, skia.Paint(AntiAlias=True, Color=skia.Color(255, 214, 102)))

def timeline(cv, year, y0=1500, y1=2026):
    yb = cv.H - 58; x0, x1 = 34, cv.W - 34
    cv.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, yb - 2, x1, yb + 2), 2, 2), skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 110)))
    k = (year - y0) / (y1 - y0); xd = x0 + (x1 - x0) * k
    cv.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, yb - 2, xd, yb + 2), 2, 2), skia.Paint(AntiAlias=True, Color=skia.Color(255, 205, 80, 230)))
    cv.c.drawCircle(xd, yb, 9, skia.Paint(AntiAlias=True, Color=skia.Color(255, 196, 60, 160), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
    cv.c.drawCircle(xd, yb, 5, skia.Paint(AntiAlias=True, Color=skia.Color(255, 230, 140)))
    f = font(9, False)
    for yy in (1500, 1841, 1890, 1963):
        xx = x0 + (x1 - x0) * (yy - y0) / (y1 - y0)
        cv.c.drawString(str(yy), xx - 10, yb + 18, f, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 170)))

def glass_card(cv, img, x, y, big, unit, w=210, h=96, scale=1.0):
    if scale <= 0.01:
        return
    cv.c.save(); cv.c.translate(x, y + h / 2); cv.c.scale(scale, scale); cv.c.translate(-x, -(y + h / 2))
    _card(cv, x, y, big, unit, w, h, blur=scale > 0.6)
    cv.c.restore()

def _card(cv, x, y, big, unit, w, h, blur=True):
    x0, y0 = int(x - w / 2), int(y)
    # frosted: blur the frame behind (done on img directly before skia overlay is composited)
    cv.surface.flushAndSubmit()
    roi = cv.arr[y0:y0 + h, x0:x0 + w, :3]
    if roi.size and blur:
        cv.arr[y0:y0 + h, x0:x0 + w, :3] = cv2.GaussianBlur(roi, (0, 0), 9)
    r = skia.Rect(x0, y0, x0 + w, y0 + h)
    cv.c.drawRRect(skia.RRect.MakeRectXY(r.makeOffset(0, 5), 18, 18), skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 90), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8)))
    cv.c.drawRRect(skia.RRect.MakeRectXY(r, 18, 18), skia.Paint(AntiAlias=True, Color=skia.Color(14, 18, 28, 150)))
    hl = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(x0, y0), (x0, y0 + h * 0.5)], [skia.Color(255, 255, 255, 50), skia.Color(255, 255, 255, 0)]))
    cv.c.drawRRect(skia.RRect.MakeRectXY(r, 18, 18), hl)
    cv.c.drawRRect(skia.RRect.MakeRectXY(r, 18, 18), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.2, Color=skia.Color(255, 255, 255, 150)))
    fb = font(int(h * 0.48)); fu = font(int(h * 0.125))
    cv.c.drawString(big, x0 + (w - text_w(big, fb)) / 2, y0 + h * 0.56, fb, skia.Paint(AntiAlias=True, Color=skia.Color(255, 214, 102)))
    cv.c.drawString(unit, x0 + (w - text_w(unit, fu)) / 2, y0 + h * 0.82, fu, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))

# ---- flags (drawn with code, correct designs)
def flag(cv, x, y, kind, s=1.0, wave=0.0):
    pw, ph = 34 * s, 22 * s
    pole = skia.Paint(AntiAlias=True, Color=skia.Color(70, 60, 50), StrokeWidth=2 * s)
    cv.c.drawLine(x, y, x, y - 46 * s, pole)
    fx, fy = x, y - 46 * s
    cv.c.save(); cv.c.translate(fx, fy)
    path_clip = skia.Path()
    path_clip.moveTo(0, 0)
    n = 12
    for i in range(n + 1):
        xx = pw * i / n; path_clip.lineTo(xx, math.sin(i / n * 3 + wave) * 2 * s * i / n)
    for i in range(n, -1, -1):
        xx = pw * i / n; path_clip.lineTo(xx, ph + math.sin(i / n * 3 + wave) * 2 * s * i / n)
    path_clip.close()
    cv.c.clipPath(path_clip, doAntiAlias=True)
    P = lambda *c: skia.Paint(AntiAlias=True, Color=skia.Color(*c))
    if kind == "brunei_old":          # plain yellow (pre-1906)
        cv.c.drawRect(skia.Rect(0, -3, pw, ph + 3), P(247, 224, 23))
    elif kind == "brunei":            # yellow, white + black diagonal bands, red crest
        cv.c.drawRect(skia.Rect(0, -3, pw, ph + 3), P(247, 224, 23))
        p = skia.Path(); p.moveTo(0, ph * 0.18); p.lineTo(pw, ph * 0.62); p.lineTo(pw, ph * 0.82); p.lineTo(0, ph * 0.38); p.close()
        cv.c.drawPath(p, P(255, 255, 255))
        p = skia.Path(); p.moveTo(0, ph * 0.38); p.lineTo(pw, ph * 0.82); p.lineTo(pw, ph * 1.02); p.lineTo(0, ph * 0.58); p.close()
        cv.c.drawPath(p, P(0, 0, 0))
        cv.c.drawCircle(pw / 2, ph / 2, ph * 0.2, P(206, 17, 38))
    elif kind == "sarawak_raj":      # yellow, cross: left half black, right half red, crown
        cv.c.drawRect(skia.Rect(0, -3, pw, ph + 3), P(255, 210, 0))
        b = ph * 0.22
        cv.c.drawRect(skia.Rect(pw / 2 - b / 2, -3, pw / 2, ph + 3), P(0, 0, 0))
        cv.c.drawRect(skia.Rect(0, ph / 2 - b / 2, pw / 2, ph / 2 + b / 2), P(0, 0, 0))
        cv.c.drawRect(skia.Rect(pw / 2, -3, pw / 2 + b / 2, ph + 3), P(204, 0, 0))
        cv.c.drawRect(skia.Rect(pw / 2, ph / 2 - b / 2, pw, ph / 2 + b / 2), P(204, 0, 0))
        cv.c.drawCircle(pw / 2, ph / 2, b * 0.55, P(255, 210, 0))
    elif kind == "uk":
        cv.c.drawRect(skia.Rect(0, -3, pw, ph + 3), P(1, 33, 105))
        for a, wdt, col in ((0, 0.2, (255, 255, 255)), (0, 0.07, (200, 16, 46))):
            st = skia.Paint(AntiAlias=True, Color=skia.Color(*col), StrokeWidth=ph * wdt)
            cv.c.drawLine(0, 0, pw, ph, st); cv.c.drawLine(0, ph, pw, 0, st)
        cv.c.drawRect(skia.Rect(pw * 0.42, -3, pw * 0.58, ph + 3), P(255, 255, 255))
        cv.c.drawRect(skia.Rect(0, ph * 0.36, pw, ph * 0.64), P(255, 255, 255))
        cv.c.drawRect(skia.Rect(pw * 0.46, -3, pw * 0.54, ph + 3), P(200, 16, 46))
        cv.c.drawRect(skia.Rect(0, ph * 0.42, pw, ph * 0.58), P(200, 16, 46))
    elif kind == "malaysia":        # 14 red/white stripes, blue canton, crescent + star
        for i in range(14):
            cv.c.drawRect(skia.Rect(0, ph * i / 14 - (3 if i == 0 else 0), pw, ph * (i + 1) / 14 + (3 if i == 13 else 0)),
                          P(204, 0, 1) if i % 2 == 0 else P(255, 255, 255))
        cv.c.drawRect(skia.Rect(0, -3, pw * 0.5, ph * 8 / 14), P(1, 0, 102))
        cx, cy, r = pw * 0.2, ph * 4 / 14, ph * 0.2
        cv.c.drawCircle(cx, cy, r, P(255, 204, 0)); cv.c.drawCircle(cx + r * 0.3, cy, r * 0.85, P(1, 0, 102))
        cv.c.drawCircle(cx + r * 1.05, cy, r * 0.32, P(255, 204, 0))
    cv.c.restore()

def figure(cv, x, y, s, robe, hat, skin=(225, 186, 150), pose="stand", t=0.0, hat_kind="cap"):
    """small 3D-looking person standing at ground point (x, y); s = height in px"""
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 80), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, s * 0.05))
    cv.c.drawOval(skia.Rect(x - s * 0.22, y - s * 0.05, x + s * 0.3, y + s * 0.06), sh)
    bob = -abs(math.sin(t * 6)) * s * 0.12 if pose == "jump" else 0
    lean = s * 0.08 if pose == "bow" else 0
    y = y + bob
    def shade(c, k): return skia.Color(*(int(min(255, v * k)) for v in c))
    body = skia.Rect(x - s * 0.17, y - s * 0.62, x + s * 0.17, y)
    gr = skia.GradientShader.MakeLinear([(body.left(), 0), (body.right(), 0)], [shade(robe, 1.25), shade(robe, 0.75)])
    cv.c.drawRRect(skia.RRect.MakeRectXY(body, s * 0.15, s * 0.15), skia.Paint(AntiAlias=True, Shader=gr))
    cv.c.drawRRect(skia.RRect.MakeRectXY(body, s * 0.15, s * 0.15), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.2, Color=skia.Color(30, 25, 20, 200)))
    hx, hy, hr = x + lean, y - s * 0.75, s * 0.14
    hg = skia.GradientShader.MakeRadial((hx - hr * 0.3, hy - hr * 0.3), hr * 1.4, [shade(skin, 1.15), shade(skin, 0.8)])
    cv.c.drawCircle(hx, hy, hr, skia.Paint(AntiAlias=True, Shader=hg))
    cv.c.drawCircle(hx, hy, hr, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.0, Color=skia.Color(30, 25, 20, 160)))
    eye = skia.Paint(AntiAlias=True, Color=skia.Color(40, 30, 25))
    cv.c.drawCircle(hx - hr * 0.35, hy, hr * 0.12, eye); cv.c.drawCircle(hx + hr * 0.35, hy, hr * 0.12, eye)
    hp = skia.Paint(AntiAlias=True, Color=skia.Color(*hat))
    if hat_kind == "songkok":
        cv.c.drawRect(skia.Rect(hx - hr * 0.95, hy - hr * 1.6, hx + hr * 0.95, hy - hr * 0.55), hp)
    elif hat_kind == "top":
        cv.c.drawRect(skia.Rect(hx - hr * 0.7, hy - hr * 2.1, hx + hr * 0.7, hy - hr * 0.6), hp)
        cv.c.drawRect(skia.Rect(hx - hr * 1.2, hy - hr * 0.75, hx + hr * 1.2, hy - hr * 0.5), hp)
    elif hat_kind == "pith":
        cv.c.drawOval(skia.Rect(hx - hr * 1.3, hy - hr * 0.95, hx + hr * 1.3, hy - hr * 0.45), hp)
        cv.c.drawOval(skia.Rect(hx - hr * 0.85, hy - hr * 1.7, hx + hr * 0.85, hy - hr * 0.5), hp)
    # arms
    ap = skia.Paint(AntiAlias=True, Color=shade(robe, 0.9), StrokeWidth=s * 0.08, StrokeCap=skia.Paint.kRound_Cap)
    if pose == "wave":
        cv.c.drawLine(x + s * 0.15, y - s * 0.5, x + s * 0.32, y - s * (0.78 + 0.06 * math.sin(t * 10)), ap)
    elif pose == "shake":
        cv.c.drawLine(x + s * 0.15, y - s * 0.45, x + s * 0.32, y - s * 0.38, ap)
    elif pose == "shake_l":
        cv.c.drawLine(x - s * 0.15, y - s * 0.45, x - s * 0.32, y - s * 0.38, ap)

def ship(cv, x, y, s, flag_kind):
    hull = skia.Path(); hull.moveTo(x - s, y - s * 0.25); hull.lineTo(x + s, y - s * 0.25); hull.lineTo(x + s * 0.7, y + s * 0.1); hull.lineTo(x - s * 0.8, y + s * 0.1); hull.close()
    cv.c.drawOval(skia.Rect(x - s * 1.3, y, x + s * 1.3, y + s * 0.25), skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 90)))
    cv.c.drawPath(hull, skia.Paint(AntiAlias=True, Color=skia.Color(92, 58, 36)))
    cv.c.drawLine(x, y - s * 0.25, x, y - s * 1.5, skia.Paint(AntiAlias=True, Color=skia.Color(60, 40, 30), StrokeWidth=2))
    sail = skia.Path(); sail.moveTo(x - s * 0.7, y - s * 1.3); sail.lineTo(x + s * 0.6, y - s * 1.3); sail.lineTo(x + s * 0.5, y - s * 0.4); sail.lineTo(x - s * 0.6, y - s * 0.4); sail.close()
    cv.c.drawPath(sail, skia.Paint(AntiAlias=True, Color=skia.Color(245, 240, 228)))
    flag(cv, x + 1, y - s * 1.0, flag_kind, s=s / 40)

def derrick(cv, x, y, s):
    P = skia.Paint(AntiAlias=True, Color=skia.Color(40, 40, 46), StrokeWidth=max(1.5, s * 0.04), Style=skia.Paint.kStroke_Style)
    cv.c.drawLine(x - s * 0.35, y, x, y - s, P); cv.c.drawLine(x + s * 0.35, y, x, y - s, P)
    for k in (0.25, 0.5, 0.75):
        w = 0.35 * (1 - k)
        cv.c.drawLine(x - s * w, y - s * k, x + s * w, y - s * k, P)
        cv.c.drawLine(x - s * (0.35 * (1 - k + 0.25)), y - s * (k - 0.25), x + s * w, y - s * k, P)
    jet = skia.Paint(AntiAlias=True, Color=skia.Color(20, 18, 16, 220), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, s * 0.06))
    cv.c.drawOval(skia.Rect(x - s * 0.12, y - s * 1.55, x + s * 0.12, y - s * 0.95), jet)

def coin(cv, x, y, r):
    cv.c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((x - r * 0.3, y - r * 0.3), r * 1.5, [skia.Color(255, 236, 140), skia.Color(200, 140, 20)])))
    cv.c.drawCircle(x, y, r * 0.7, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1, Color=skia.Color(150, 100, 10)))

def pen(cv, x, y, s, t=0.0):
    cv.c.save(); cv.c.translate(x, y); cv.c.rotate(-35 + 6 * math.sin(t * 8))
    cv.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-s * 0.08, -s, s * 0.08, 0), 3, 3), skia.Paint(AntiAlias=True, Color=skia.Color(30, 30, 40)))
    p = skia.Path(); p.moveTo(-s * 0.08, 0); p.lineTo(s * 0.08, 0); p.lineTo(0, s * 0.25); p.close()
    cv.c.drawPath(p, skia.Paint(AntiAlias=True, Color=skia.Color(220, 180, 60)))
    cv.c.restore()
    # paper
    cv.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - s * 0.5, y + s * 0.2, x + s * 0.7, y + s * 0.95), 4, 4), skia.Paint(AntiAlias=True, Color=skia.Color(250, 244, 226, 235)))
    for i in range(3):
        cv.c.drawLine(x - s * 0.4, y + s * (0.38 + i * 0.16), x + s * 0.55, y + s * (0.38 + i * 0.16), skia.Paint(AntiAlias=True, Color=skia.Color(120, 110, 100), StrokeWidth=1))

class Overlay:
    def __init__(self, img):
        self.H, self.W = img.shape[:2]
        rgba = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])
        self.arr = np.ascontiguousarray(rgba)
        self.surface = skia.Surface(self.arr, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
        self.c = self.surface.getCanvas()

    def image(self):
        self.surface.flushAndSubmit()
        return self.arr[..., :3].copy()

# =========================================================================== documentary typography (v3)
_TF = {}
def tf(name):
    paths = {"serif": "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBold.ttf",
             "serif_i": "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-Italic.ttf",
             "sb": "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", "md": "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
             "lt": "/usr/share/fonts/opentype/inter/Inter-Light.otf"}
    if name not in _TF: _TF[name] = skia.Typeface.MakeFromFile(paths[name])
    return _TF[name]

def tracked_width(text, f, tr):
    return sum(f.measureText(ch) for ch in text) + tr * (len(text) - 1)

def draw_tracked(c, text, x, y, f, tr, paint):
    for ch in text:
        c.drawString(ch, x, y, f, paint); x += f.measureText(ch) + tr

def _shadow(alpha=150, blur=3):
    return skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, alpha), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))

def place_label(cv, x, y, text, scale=1.0, size=11, accent=(255, 255, 255), pin=True):
    """city / point label: pin + hairline + tracked caps, no box"""
    if x is None or scale <= 0.01: return
    a = int(255 * clamp01(scale))
    f = skia.Font(tf("sb"), size); tr = size * 0.18
    w = tracked_width(text.upper(), f, tr)
    lift = 16 * min(1, scale)
    cv.c.saveLayerAlpha(None, a)
    if pin:
        cv.c.drawCircle(x, y, 5, skia.Paint(AntiAlias=True, Color=skia.Color(*accent, 70)))
        cv.c.drawCircle(x, y, 2.4, skia.Paint(AntiAlias=True, Color=skia.Color(*accent)))
        cv.c.drawLine(x, y - 4, x, y - lift, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 200), StrokeWidth=1))
    else:
        lift = 0
    tx = min(max(x - w / 2, 12), cv.W * 0.84 - w); ty = y - lift - 5
    draw_tracked(cv.c, text.upper(), tx, ty + 1, f, tr, _shadow(170, 2.5))
    draw_tracked(cv.c, text.upper(), tx, ty, f, tr, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    cv.c.restore()

def clamp01(x): return max(0.0, min(1.0, x))

def year_title(cv, text, prev=None, k=1.0, sub=None):
    def one(tx, alpha, dy):
        if alpha <= 0: return
        f = skia.Font(tf("serif"), 40 if tx[0].isdigit() else 30)
        w = f.measureText(tx); x = (cv.W - w) / 2; y = 78 + dy
        cv.c.saveLayerAlpha(None, int(255 * alpha))
        cv.c.drawString(tx, x, y + 1, f, _shadow(160, 4))
        cv.c.drawString(tx, x, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(255, 250, 240)))
        cv.c.drawRect(skia.Rect(cv.W / 2 - 16, y + 9, cv.W / 2 + 16, y + 10.5), skia.Paint(AntiAlias=True, Color=skia.Color(236, 190, 90)))
        cv.c.restore()
    if prev is not None and prev != text and k < 1:
        one(prev, 1 - k, -8 * k); one(text, k, 8 * (1 - k))
    else:
        one(text, 1, 0)

def timeline2(cv, year, y0=1850, y1=2026, ticks=(1850, 1900, 1950, 2000)):
    yb = 104; x0, x1 = cv.W * 0.2, cv.W * 0.8
    cv.c.drawLine(x0, yb, x1, yb, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 90), StrokeWidth=1))
    k = (year - y0) / (y1 - y0); xd = x0 + (x1 - x0) * k
    cv.c.drawLine(x0, yb, xd, yb, skia.Paint(AntiAlias=True, Color=skia.Color(236, 190, 90, 230), StrokeWidth=1.5))
    f = skia.Font(tf("md"), 7)
    for yy in ticks:
        xx = x0 + (x1 - x0) * (yy - y0) / (y1 - y0)
        cv.c.drawLine(xx, yb - 3, xx, yb + 3, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 120), StrokeWidth=1))
        cv.c.drawString(str(yy), xx - 9, yb + 14, f, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 140)))
    cv.c.drawCircle(xd, yb, 6, skia.Paint(AntiAlias=True, Color=skia.Color(236, 190, 90, 90)))
    cv.c.drawCircle(xd, yb, 3, skia.Paint(AntiAlias=True, Color=skia.Color(255, 236, 190)))

def stat_card(cv, x, y, big, caption, k=1.0, w=200, h=86):
    """minimal stat: dark frosted panel, gold rule on the left, serif number, tracked caption"""
    if k <= 0.01: return
    w = max(w, skia.Font(tf("serif"), int(h * 0.62)).measureText(big) + 40, tracked_width(caption.upper(), skia.Font(tf("sb"), 9), 1.8) + 40)
    cv.surface.flushAndSubmit()
    x0, y0 = int(x - w / 2), int(y)
    S = getattr(cv, "S", 1.0)
    X0, Y0, X1, Y1 = int(x0 * S), int(y0 * S), int((x0 + w) * S), int((y0 + h) * S)
    roi = cv.arr[Y0:Y1, X0:X1, :3]
    if roi.size and k > 0.5:
        cv.arr[Y0:Y1, X0:X1, :3] = cv2.GaussianBlur(roi, (0, 0), 7 * S)
    cv.c.saveLayerAlpha(None, int(255 * clamp01(k)))
    cv.c.translate(0, 10 * (1 - clamp01(k)))
    r = skia.Rect(x0, y0, x0 + w, y0 + h)
    cv.c.drawRRect(skia.RRect.MakeRectXY(r, 6, 6), skia.Paint(AntiAlias=True, Color=skia.Color(10, 14, 22, 165)))
    cv.c.drawRRect(skia.RRect.MakeRectXY(r, 6, 6), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=0.8, Color=skia.Color(255, 255, 255, 60)))
    cv.c.drawRect(skia.Rect(x0, y0 + 12, x0 + 2.5, y0 + h - 12), skia.Paint(AntiAlias=True, Color=skia.Color(236, 190, 90)))
    fb = skia.Font(tf("serif"), int(h * 0.62))
    cv.c.drawString(big, x0 + 18, y0 + h * 0.6, fb, skia.Paint(AntiAlias=True, Color=skia.Color(255, 236, 190)))
    fc = skia.Font(tf("sb"), 9)
    draw_tracked(cv.c, caption.upper(), x0 + 19, y0 + h - 14, fc, 1.8, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 215)))
    cv.c.restore()

def ground_text(img, cam, text, lon, lat, height_km, alpha=0.85, serif=False, track=0.35, color=(255, 255, 255)):
    """a name lying on the map: drawn flat, projected through the camera (perspective, moves with the map)"""
    if alpha <= 0.01: return img
    face = tf("serif_i") if serif else tf("sb")
    fs = 96; f = skia.Font(face, fs); tr = fs * track
    txt = text if serif else text.upper()
    tw = tracked_width(txt, f, tr); pad = 30
    Wt, Ht = int(tw + 2 * pad), int(fs * 1.5)
    arr = np.zeros((Ht, Wt, 4), np.uint8)
    s = skia.Surface(arr, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    c = s.getCanvas()
    draw_tracked(c, txt, pad, fs * 1.08, f, tr, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 140), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)))
    draw_tracked(c, txt, pad, fs * 1.05, f, tr, skia.Paint(AntiAlias=True, Color=skia.Color(*color)))
    s.flushAndSubmit()
    cx, cy = geo.ll2km(lon, lat)
    kmpp = height_km / fs                                     # km per text pixel
    A = np.array([[kmpp, 0, cx - Wt / 2 * kmpp], [0, -kmpp, cy + Ht / 2 * kmpp], [0, 0, 1.0]])
    Hs = cam.Hp @ A
    out = cv2.warpPerspective(arr, Hs, (cam.W, cam.H), flags=cv2.INTER_LINEAR)
    a = out[..., 3:4].astype(np.float32) / 255 * alpha
    return np.clip(img.astype(np.float32) * (1 - a) + out[..., :3].astype(np.float32) * alpha, 0, 255).astype(np.uint8)


def grade(img, past=0.0, flash=0.0, seed=0):
    """era look: the past is warm, slightly faded, with film grain; today stays clean"""
    f = img.astype(np.float32)
    if past > 0:
        lum = f @ np.array([0.299, 0.587, 0.114], np.float32)
        sep = np.stack([lum * 1.07 + 18, lum * 0.95 + 10, lum * 0.78], -1)
        warm = f * np.array([1.05, 1.0, 0.9], np.float32) + np.array([6, 3, 0], np.float32)
        f = f * (1 - past) + (warm * 0.88 + sep * 0.12) * past
    if flash > 0:
        f = f + (255 - f) * 0.55 * flash
    return np.clip(f, 0, 255).astype(np.uint8)
