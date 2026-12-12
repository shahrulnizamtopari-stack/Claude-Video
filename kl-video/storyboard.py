"""storyboard.py - one still per shot (real engine + three.js props + documentary overlays) + caption, in contact sheets."""
import os, math, json, textwrap
import numpy as np, cv2, skia
import render as R, geo
from render import Cam, GOLD, RED, CREAM, SOFTRED

OUT = os.path.join(geo.HERE, "storyboard"); os.makedirs(OUT, exist_ok=True)
KUALA, AMPANG, KLANG, MOUTH = geo.KUALA, geo.AMPANG, geo.KLANG, geo.MOUTH
AMBER = (236, 190, 90); REDA = (226, 92, 80)
WORDS = json.load(open(os.path.join(geo.HERE, "words.json")))

def at(word, n=1):
    k = 0
    for w in WORDS:
        if w["w"].lower() == word.lower():
            k += 1
            if k == n: return w["s"]
    return 0.0

def mins(c, n, r_km, poses, seed=0, px=40, chars=("miner", "miner2")):
    """a scattered group of miners around c (lon, lat)"""
    rng = np.random.default_rng(seed); out = []
    for i in range(n):
        a = rng.random() * 6.283; d = r_km * math.sqrt(rng.random())
        lon = c[0] + d * math.cos(a) / 111.0; lat = c[1] + d * math.sin(a) / 111.0 * 0.85
        out.append(dict(type="person", char=chars[i % len(chars)], pose=poses[i % len(poses)], lon=lon, lat=lat, px=px, phase=i * 0.7,
                        yaw_deg=float(rng.uniform(-40, 40))))
    return out

PATH_AMPANG = [KUALA, (101.712, 3.158), (101.728, 3.160), (101.744, 3.156), AMPANG]

def dashed_path(o, cam, pts, k=1.0, color=(255, 236, 190)):
    P = []
    for i in range(len(pts) - 1):
        for u in np.linspace(0, 1, 12, endpoint=False):
            P.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u))
    P.append(pts[-1]); P = P[:max(2, int(len(P) * k))]
    path = skia.Path(); first = True
    for ll in P:
        x, y = cam.ll(*ll)
        if x is None: continue
        if first: path.moveTo(x, y); first = False
        else: path.lineTo(x, y)
    o.c.drawPath(path, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color=skia.Color(0, 0, 0, 60),
                                  MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3)))
    o.c.drawPath(path, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.2, Color=skia.Color(*color),
                                  PathEffect=skia.DashPathEffect.Make([7, 5], 0)))

def arrow(o, cam, a, b, color=(255, 214, 102)):
    xa, ya = cam.ll(*a); xb, yb = cam.ll(*b)
    if xa is None or xb is None: return
    mx, my = (xa + xb) / 2, (ya + yb) / 2 - 0.25 * math.hypot(xb - xa, yb - ya)
    p = skia.Path(); p.moveTo(xa, ya); p.quadTo(mx, my, xb, yb)
    o.c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, Color=skia.Color(*color, 90),
                               MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4)))
    o.c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.6, Color=skia.Color(*color), StrokeCap=skia.Paint.kRound_Cap))
    ang = math.atan2(yb - my, xb - mx)
    h = skia.Path(); h.moveTo(xb, yb)
    for s in (-1, 1): h.lineTo(xb - 11 * math.cos(ang + s * 0.45), yb - 11 * math.sin(ang + s * 0.45))
    h.close(); o.c.drawPath(h, skia.Paint(AntiAlias=True, Color=skia.Color(*color)))

def tag(o, cam, ll, text, px, accent=(255, 255, 255)):
    x, y = cam.ll(*ll)
    if x is not None: R.place_label(o, x, y - px - 4, text, pin=False, accent=accent)

CAMS = {}
def shot(n):
    st = dict(layers=[], glow=None, river_glow=(), today=0.0, fire=None, flood=None)
    props = []; grd = []; past = 1.0; flash = 0.0
    def extra(o): pass
    if n == 1:
        cam = Cam(101.64, 3.11, 70, 33, -8); past = 0.0
        st.update(today=1.0, glow=("wpkl", (255, 200, 60), 1.0), layers=[("wpkl", GOLD, 0.35)])
        grd = [("Kuala Lumpur", 101.66, 3.06, 0.05, False), ("Selat Melaka", 101.33, 2.95, 0.04, True)]
        def extra(o):
            R.stat_card(o, o.W / 2, 128, "2,075,600", "penduduk KL hari ini")
            R.year_title(o, "Hari ini"); R.timeline2(o, 2026)
    elif n == 2:
        cam = Cam(101.756, 3.149, 4.2, 46, -6)
        props = mins((AMPANG[0] + 0.002, AMPANG[1] + 0.001), 14, 0.8, ["stand", "carry", "dig", "stand"], seed=1, px=48)
        def extra(o):
            R.stat_card(o, o.W / 2, 128, "87", "pelombong cina")
            R.year_title(o, "1857"); R.timeline2(o, 1857)
    elif n == 3:
        cam = Cam(101.758, 3.150, 3.6, 48, 4); flash = 0.0
        props = mins(AMPANG, 14, 0.75, ["down", "down", "down", "stand", "down", "down", "down"], seed=1, px=48) + \
                [dict(type="mosquito", lon=AMPANG[0] + 0.002, lat=AMPANG[1] + 0.001, px=90, n=40)]
        def extra(o):
            R.stat_card(o, o.W / 2, 128, "69", "mati dalam sebulan")
            R.year_title(o, "1857"); R.timeline2(o, 1857)
    elif n == 4:
        cam = Cam(101.50, 3.045, 26, 40, 62)
        st.update(river_glow=[("riv_klang", 1.0)])
        sp = (101.520, 3.046)
        props = [dict(type="person", char="abdullah", pose="point", lon=KLANG[0] + 0.004, lat=KLANG[1] + 0.012, px=66, yaw_deg=30),
                 dict(type="sampan", lon=sp[0], lat=sp[1], px=26, yaw_deg=95, crew=4)]
        grd = [("Sungai Klang", 101.585, 3.040, 0.04, True)]
        def extra(o):
            x, y = cam.ll(*KLANG); R.place_label(o, x, y, "Klang")
            tag(o, cam, (KLANG[0] + 0.004, KLANG[1] + 0.012), "Raja Abdullah", 66, AMBER)
            R.year_title(o, "1857"); R.timeline2(o, 1857)
    elif n == 5:
        cam = Cam(101.6965, 3.1505, 3.0, 47, 12)
        st.update(river_glow=[("riv_klang", 0.9), ("riv_gombak", 0.9)])
        props = [dict(type="sampan", lon=101.6935, lat=3.1445, px=30, yaw_deg=40, crew=4)]
        grd = [("Sg. Klang", 101.7095, 3.1655, 0.075, True), ("Sg. Gombak", 101.6855, 3.1655, 0.075, True)]
        def extra(o):
            x, y = cam.ll(*KUALA); R.ripple(o, x, y, 0.3); R.place_label(o, x, y, "Kuala", accent=AMBER)
            R.year_title(o, "1857"); R.timeline2(o, 1857)
    elif n == 6:
        cam = Cam(101.728, 3.150, 9, 42, -4)
        st.update(river_glow=[("riv_klang", 0.5), ("riv_gombak", 0.5)])
        props = [dict(type="person", char=("miner", "miner2")[i % 2], pose="carry", lon=101.716 + i * 0.0065, lat=3.1595 - i * 0.0006, px=34, phase=i, yaw_deg=-80)
                 for i in range(5)]
        def extra(o):
            dashed_path(o, cam, PATH_AMPANG)
            x, y = cam.ll(*KUALA); R.place_label(o, x, y, "Kuala")
            x, y = cam.ll(*AMPANG); R.ripple(o, x, y, 0.5); R.place_label(o, x, y, "Ampang", accent=AMBER)
            R.year_title(o, "1857"); R.timeline2(o, 1857)
    elif n == 7:
        cam = Cam(101.757, 3.151, 3.4, 47, -10); past = 1.0
        props = mins(AMPANG, 8, 0.6, ["down", "stand", "down", "dig"], seed=3, px=46) + \
                [dict(type="mosquito", lon=AMPANG[0], lat=AMPANG[1] + 0.003, px=120, n=40)] + \
                mins((AMPANG[0] - 0.006, AMPANG[1] - 0.006), 9, 0.4, ["carry", "stand"], seed=4, px=46)
        def extra(o):
            R.stat_card(o, o.W / 2, 128, "+150", "orang lagi dihantar")
            R.year_title(o, "1858"); R.timeline2(o, 1858)
    elif n == 8:
        cam = Cam(101.753, 3.151, 3.2, 46, -8)
        props = [dict(type="ingot", lon=AMPANG[0] - 0.003, lat=AMPANG[1] - 0.002, px=40, n=6)] + \
                mins((AMPANG[0] + 0.001, AMPANG[1] + 0.002), 6, 0.45, ["dig", "carry"], seed=5, px=46)
        def extra(o):
            R.stat_card(o, o.W / 2, 128, "Timah", "pertama dieksport")
            x, y = cam.ll(*AMPANG); R.place_label(o, x + 40, y + 60, "Ampang", accent=AMBER)
            R.year_title(o, "1859"); R.timeline2(o, 1859)
    elif n == 9:
        cam = Cam(101.6962, 3.1500, 2.2, 47, -6)
        st.update(river_glow=[("riv_klang", 0.5), ("riv_gombak", 0.5)])
        props = [dict(type="shop", lon=101.6948, lat=3.1512, px=30, n=3, yaw_deg=10), dict(type="shop", lon=101.6981, lat=3.1503, px=30, n=2, yaw_deg=-15),
                 dict(type="shop", lon=101.6962, lat=3.1468, px=30, n=3)]
        grd = [("Kuala Lumpur", 101.6962, 3.1445, 0.055, False)]
        def extra(o):
            R.year_title(o, "1860-an"); R.timeline2(o, 1862)
    elif n == 10:
        cam = Cam(101.6962, 3.1500, 2.4, 46, 8); flash = 0.25
        st.update(fire=(KUALA, 0.45, 0.9))
        props = [dict(type="shop", burn=True, lon=101.6948, lat=3.1512, px=30, n=3, yaw_deg=10), dict(type="shop", burn=True, lon=101.6981, lat=3.1503, px=30, n=2),
                 dict(type="shop", burn=True, lon=101.6962, lat=3.1468, px=30, n=3)]
        def extra(o):
            R.stat_card(o, o.W / 2, 128, "1867–74", "perang saudara selangor")
            R.year_title(o, "1872"); R.timeline2(o, 1872)
    elif n == 11:
        cam = Cam(101.6962, 3.1497, 2.2, 46, -4)
        props = [dict(type="shop", lon=101.6948, lat=3.1512, px=30, n=3, yaw_deg=10), dict(type="shop", lon=101.6981, lat=3.1503, px=30, n=2),
                 dict(type="person", char="yap", pose="wave", lon=101.6966, lat=3.1484, px=64)]
        def extra(o):
            tag(o, cam, (101.6966, 3.1484), "Yap Ah Loy", 64, AMBER)
            R.year_title(o, "1873"); R.timeline2(o, 1873)
    elif n == 12:
        cam = Cam(101.57, 3.095, 46, 36, 10)
        st.update(layers=[("selangor_old", GOLD, 0.28)], glow=("selangor_old", (255, 200, 60), 0.7), river_glow=[("riv_klang", 0.6)])
        props = [dict(type="flag", kind="uk", lon=KUALA[0], lat=KUALA[1], px=60)]
        grd = [("Selangor", 101.48, 3.25, 0.07, False), ("Selat Melaka", 101.22, 2.95, 0.045, True)]
        def extra(o):
            arrow(o, cam, KLANG, KUALA)
            x, y = cam.ll(*KLANG); R.place_label(o, x, y, "Klang")
            x, y = cam.ll(*KUALA); R.place_label(o, x - 6, y + 34, "Kuala Lumpur", accent=AMBER, pin=False)
            R.stat_card(o, o.W / 2, 128, "Ibu negeri", "selangor")
            R.year_title(o, "1880"); R.timeline2(o, 1880)
    elif n == 13:
        cam = Cam(101.6962, 3.1497, 2.6, 46, 6)
        st.update(flood=(KUALA, 0.55, 0.85), river_glow=[("riv_klang", 0.4), ("riv_gombak", 0.4)])
        props = [dict(type="shop", brick=True, lon=101.6948, lat=3.1512, px=34, n=3, yaw_deg=10), dict(type="shop", brick=True, lon=101.6981, lat=3.1503, px=34, n=2),
                 dict(type="person", char="swettenham", pose="point", lon=101.6990, lat=3.1478, px=64, yaw_deg=-20),
                 dict(type="flag", kind="uk", lon=101.6930, lat=3.1480, px=56)]
        def extra(o):
            tag(o, cam, (101.6990, 3.1478), "Swettenham", 64, CREAM)
            R.stat_card(o, o.W / 2, 128, "Batu bata", "lepas kebakaran + banjir")
            R.year_title(o, "1881"); R.timeline2(o, 1881)
    elif n == 14:
        cam = Cam(101.757, 3.150, 3.6, 47, 6)
        props = mins(AMPANG, 18, 0.9, ["stand", "dig", "carry"], seed=7, px=46)
        def extra(o):
            R.stat_card(o, o.W / 2, 128, "18", "yang tinggal")
            R.year_title(o, "1857"); R.timeline2(o, 1857)
    elif n == 15:
        cam = Cam(101.80, 3.55, 520, 24, -6); past = 0.0
        st.update(today=1.0, layers=[("wpkl", GOLD, 0.9)], glow=("wpkl", (255, 200, 60), 1.4))
        props = [dict(type="flag", kind="malaysia", lon=KUALA[0], lat=KUALA[1] + 0.05, px=70)]
        grd = [("Selat Melaka", 100.5, 2.9, 0.045, True), ("Semenanjung", 102.4, 4.3, 0.05, False)]
        def extra(o):
            x, y = cam.ll(*KUALA); R.ripple(o, x, y, 0.4); R.place_label(o, x + 4, y + 40, "Kuala Lumpur", accent=AMBER, pin=False)
            R.stat_card(o, o.W / 2, 128, "87 → 2 juta", "dari lumpur ke ibu kota")
            R.year_title(o, "Hari ini"); R.timeline2(o, 2026)
    CAMS[n] = cam
    img = R.compose_map(cam, st["layers"], glow=st["glow"], river_glow=st["river_glow"], today=st["today"], fire=st["fire"], flood=st["flood"], cloud_t=n * 0.3)
    wkm = cam.km_per_px * cam.W
    for text, lon, lat, h, serif in grd:
        img = R.ground_text(img, cam, text, lon, lat, wkm * h, 0.85, serif=serif, track=0.06 if serif else 0.35,
                            color=(225, 245, 255) if serif and text.startswith("S") and "Selat" not in text else (255, 255, 255))
    return img, props, extra, past, flash

LINES = {
    1: ("Kuala Lumpur hari ni ada lebih dua juta orang.", at("Kuala")),
    2: ("Tapi dia bermula dengan 87 pelombong.", at("Tapi")),
    3: ("Dan dalam masa sebulan, 69 daripada mereka mati.", at("Dan")),
    4: ("1857. Raja Abdullah hantar mereka naik Sungai Klang, cari bijih timah.", at("Lapan", 2)),
    5: ("Mereka mendarat di kuala berlumpur, tempat Sungai Gombak bertemu Sungai Klang,", at("Mereka", 2)),
    6: ("lalu masuk hutan Ampang.", at("lalu")),
    7: ("Hutan tu penuh malaria. Tapi Raja Abdullah hantar 150 orang lagi.", at("Hutan", 2)),
    8: ("Dua tahun kemudian, timah pertama keluar.", at("Dua", 2)),
    9: ("Peniaga datang, kedai tumbuh, dan kuala tu dikenali sebagai Kuala Lumpur.", at("Peniaga")),
    10: ("Kemudian, perang saudara. 1872, Kuala Lumpur ditawan dan dibakar.", at("Kemudian", 2)),
    11: ("Yap Ah Loy bina semula.", at("Yap")),
    12: ("1880, jadi ibu negeri Selangor.", at("Lapan", 4)),
    13: ("Setahun kemudian, terbakar lagi, lepas tu banjir. British paksa semua bangunan guna batu bata.", at("Setahun")),
    14: ("87 orang masuk hutan. Sebulan kemudian, cuma 18 yang tinggal.", at("Lapan", 6)),
    15: ("Dan dari lumpur tu, lahir ibu kota Malaysia.", at("Dan", 4)),
}
ORDER = list(range(1, 16))

THREE = None
def panel(n):
    global THREE
    img, props, extra, past, flash = shot(n)
    if props:
        import props3d
        if THREE is None: THREE = props3d.Three()
        img = props3d.composite(img, THREE.render(CAMS[n], props, t=0.3 + n * 0.17))
    img = R.grade(img, past, flash)
    o = R.Overlay(img)
    extra(o)
    frame = o.image()
    cap_h = 150
    pan = np.full((640 + cap_h, 360, 3), 18, np.uint8); pan[:640] = frame
    oc = R.Overlay(pan)
    line, t = LINES[n]
    oc.c.drawString(f"SHOT {ORDER.index(n) + 1}", 14, 668, R.font(15), skia.Paint(AntiAlias=True, Color=skia.Color(255, 205, 80)))
    oc.c.drawString(f"{int(t // 60)}:{int(t % 60):02d}", 300, 668, R.font(13, False), skia.Paint(AntiAlias=True, Color=skia.Color(200, 200, 200)))
    for i, l in enumerate(textwrap.wrap(line, 40)):
        oc.c.drawString(l, 14, 694 + i * 19, R.font(14, False), skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    out = oc.image()
    cv2.imwrite(os.path.join(OUT, f"shot{n:02d}.png"), out[..., ::-1])
    return out

if __name__ == "__main__":
    import sys, glob
    shots = [int(a) for a in sys.argv[1:]] or ORDER
    pans = {n: panel(n) for n in shots}
    if THREE: THREE.close()
    if shots == ORDER:
        gap = 10
        for f in glob.glob(os.path.join(OUT, "storyboard_*.jpg")): os.remove(f)
        for si, grp in enumerate([ORDER[:6], ORDER[6:12], ORDER[12:]]):
            cols = 3; rows = math.ceil(len(grp) / 3)
            ph, pw = pans[1].shape[:2]
            sheet = np.full((rows * ph + (rows + 1) * gap, cols * pw + (cols + 1) * gap, 3), 8, np.uint8)
            for i, n in enumerate(grp):
                r, c = divmod(i, 3)
                sheet[gap + r * (ph + gap):gap + r * (ph + gap) + ph, gap + c * (pw + gap):gap + c * (pw + gap) + pw] = pans[n]
            cv2.imwrite(os.path.join(OUT, f"storyboard_{si + 1}.jpg"), sheet[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("ok")
