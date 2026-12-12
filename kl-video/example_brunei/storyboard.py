"""storyboard.py - one still per shot + caption, assembled into contact sheets."""
import os, math, textwrap
import numpy as np, cv2, skia
import render as R
from render import Cam, Overlay, GOLD, RED, CREAM, SOFTRED

OUT = os.path.join(R.geo.HERE, "storyboard"); os.makedirs(OUT, exist_ok=True)
FIG = 74  # figure height in px

BSB = (114.94, 4.89); LIMB = (115.01, 4.75); KCH = (110.35, 1.55); LAB = (115.22, 5.30)
SDK = (118.07, 5.84); SERIA = (114.33, 4.61); KUL = (101.69, 3.14)

def P(cam, ll):
    return cam.ll(*ll)

SAR_ALL = [("s1841", RED, .8), ("s1853", RED, .8), ("s1861", RED, .8), ("s1882", RED, .8), ("trusan", RED, .8), ("lawas", RED, .8)]
BRIT = [("labuan", CREAM, .85), ("sabah", CREAM, .75)]

CAMS = {}
def shot(n):
    lab = []; extra = None; props = []
    if n == 1:
        cam = Cam(115.6, 4.6, 950, 34)
        img = R.compose_map(cam, [("malaysia", RED, .82), ("brunei", GOLD, .9)], empire_ghost=1.0,
                            glow=("brunei", (255, 200, 60), 1))
        def extra(o):
            R.glass_card(o, IMG, 180, 112, "97%", "TANAH BRUNEI HILANG")
            R.pill_label(o, *P(cam, (113.0, 2.6)), "SARAWAK", dot=(210, 52, 44))
            R.pill_label(o, *P(cam, (117.2, 5.6)), "SABAH", dot=(210, 52, 44))
            x, y = P(cam, BSB); R.ripple(o, x, y, .3); R.pill_label(o, x, y + 40, "BRUNEI")
            R.year_pill(o, "HARI INI"); R.timeline(o, 2026)
        props = [dict(type="flag", kind="malaysia", lon=112.2, lat=1.9, px=85),
                 dict(type="flag", kind="malaysia", lon=116.6, lat=5.0, px=85)]
    elif n == 2:
        cam = Cam(117.0, 6.8, 2000, 26)
        img = R.compose_map(cam, [("empire", GOLD, .9)], glow=("empire", (255, 200, 60), .8))
        def extra(o):
            R.pill_label(o, *P(cam, (121.0, 6.0)), "SULU")
            R.pill_label(o, *P(cam, (121.0, 14.6)), "LUZON"); R.pill_label(o, *P(cam, (113.8, 0.6)), "BORNEO", dot=(255, 255, 255))
            x, y = P(cam, BSB); R.pill_label(o, x, y + 40, "BRUNEI")
            R.year_pill(o, "1500-an"); R.timeline(o, 1520)
        props = [dict(type="person", char="sultan", pose="wave", lon=BSB[0] + 0.5, lat=BSB[1] - 0.2, px=FIG),
                 dict(type="flag", kind="brunei_old", lon=BSB[0] - 0.6, lat=BSB[1] - 0.3, px=62)]
    elif n == 3:
        cam = Cam(110.55, 2.0, 420, 38)
        img = R.compose_map(cam, [("empire", GOLD, .78)])
        def extra(o):
            kx, ky = P(cam, KCH); R.pill_label(o, kx, ky + 44, "KUCHING")
            jx, jy = P(cam, (110.55, 1.62)); R.pill_label(o, jx, jy - FIG - 16, "JAMES BROOKE", dot=(200, 16, 46))
            R.year_pill(o, "1839"); R.timeline(o, 1839)
        props = [dict(type="ship", flag="uk", lon=110.1, lat=2.35, px=70, yaw_deg=70),
                 dict(type="person", char="james", pose="wave", lon=110.55, lat=1.62, px=FIG)]
    elif n == 4:
        cam = Cam(110.65, 1.45, 260, 42)
        img = R.compose_map(cam, [("empire", GOLD, .78)], waves=[("s1841", RED, KCH, 70, .85)])
        def extra(o):
            R.pill_label(o, *P(cam, (110.9, 1.0)), "SARAWAK", dot=(210, 52, 44))
            R.year_pill(o, "1841"); R.timeline(o, 1841)
        props = [dict(type="person", char="james", pose="shake", lon=110.42, lat=1.25, px=FIG, yaw_deg=55),
                 dict(type="person", char="pembesar", pose="shake", lon=110.62, lat=1.25, px=FIG, yaw_deg=-55),
                 dict(type="flag", kind="sarawak_raj", lon=KCH[0], lat=KCH[1], px=66)]
    elif n == 5:
        cam = Cam(115.2, 5.15, 75, 44)
        img = R.compose_map(cam, [("empire", GOLD, .78), ("labuan", CREAM, .9)])
        def extra(o):
            x, y = P(cam, LAB); R.ripple(o, x, y, .55)
            R.pill_label(o, x, y + 46, "LABUAN", dot=(240, 226, 196))
            R.year_pill(o, "1846"); R.timeline(o, 1846)
        props = [dict(type="flag", kind="uk", lon=LAB[0], lat=LAB[1] + 0.02, px=80),
                 dict(type="ship", flag="uk", lon=115.05, lat=5.42, px=60, yaw_deg=-60)]
    elif n == 6:
        cam = Cam(117.3, 5.4, 620, 34)
        img = R.compose_map(cam, [("empire", GOLD, .78), ("labuan", CREAM, .9)] + SAR_ALL[:3],
                            waves=[("sabah", CREAM, SDK, 900, .8)])
        def extra(o):
            R.pill_label(o, *P(cam, SDK), "SANDAKAN", dot=(240, 226, 196))
            R.pill_label(o, *P(cam, (117.3, 6.4)), "SABAH", dot=(240, 226, 196))
            R.year_pill(o, "1877"); R.timeline(o, 1877)
        props = [dict(type="person", char="sultan", pose="bow", lon=115.6, lat=4.75, px=FIG, yaw_deg=40),
                 dict(type="treaty", lon=116.35, lat=4.75, px=70),
                 dict(type="person", char="overbeck", pose="stand", lon=117.0, lat=4.85, px=FIG, yaw_deg=-20),
                 dict(type="person", char="dent", pose="wave", lon=117.55, lat=4.55, px=FIG, yaw_deg=-35)]
    elif n == 7:
        cam = Cam(113.2, 2.9, 760, 32, heading=18)
        img = R.compose_map(cam, [("empire", GOLD, .78)] + SAR_ALL[:4] + [("trusan", RED, .8)] + BRIT,
                            glow=None)
        def extra(o):
            R.pill_label(o, *P(cam, (112.5, 2.3)), "SARAWAK", dot=(210, 52, 44))
            R.pill_label(o, *P(cam, (114.7, 4.4)), "BRUNEI")
            R.year_pill(o, "1885"); R.timeline(o, 1885)
        props = [dict(type="flag", kind="sarawak_raj", lon=113.35, lat=3.15, px=64),
                 dict(type="person", char="charles", pose="wave", lon=113.9, lat=3.05, px=FIG)]
    elif n == 8:
        cam = Cam(115.0, 4.6, 140, 46)
        img = R.compose_map(cam, [("brunei", GOLD, .8)] + SAR_ALL + BRIT, waves=[("limbang", RED, LIMB, 140, .85)],
                            glow=("brunei", (255, 200, 60), 1))
        def extra(o):
            R.ripple(o, *P(cam, LIMB), .1, color=(255, 140, 120))
            x, y = P(cam, (115.0, 4.55))
            R.pill_label(o, *P(cam, (114.72, 4.6)), "BRUNEI"); R.pill_label(o, *P(cam, (115.25, 4.4)), "TEMBURONG")
            R.pill_label(o, x, y + 40, "LIMBANG", dot=(210, 52, 44))
            R.year_pill(o, "1890"); R.timeline(o, 1890)
        props = [dict(type="flag", kind="sarawak_raj", lon=114.985, lat=4.56, px=74),
                 dict(type="person", char="charles", pose="plant", lon=115.02, lat=4.56, px=FIG, yaw_deg=-30)]
    elif n == 9:
        cam = Cam(116.2, 5.0, 1900, 30)
        img = R.compose_map(cam, [("brunei", GOLD, .85), ("limbang", RED, .8)] + SAR_ALL + BRIT, empire_ghost=1.0,
                            glow=("brunei", (255, 200, 60), 1))
        def extra(o):
            R.glass_card(o, IMG, 180, 120, "33x", "LEBIH KECIL")
            R.pill_label(o, *P(cam, (114.8, 4.6)), "BRUNEI")
            R.year_pill(o, "1905"); R.timeline(o, 1905)
    elif n == 10:
        cam = Cam(114.8, 4.45, 220, 42)
        img = R.compose_map(cam, [("brunei", GOLD, .8), ("limbang", RED, .8)] + SAR_ALL + BRIT,
                            glow=("brunei", (255, 200, 60), .45))
        def extra(o):
            R.pill_label(o, *P(cam, (114.7, 4.55)), "BRUNEI")
            R.pill_label(o, *P(cam, (114.3, 3.9)), "SARAWAK", dot=(210, 52, 44))
            R.pill_label(o, *P(cam, (115.35, 4.2)), "SARAWAK", dot=(210, 52, 44))
            R.year_pill(o, "1905"); R.timeline(o, 1905)
    elif n == 11:
        cam = Cam(114.38, 4.58, 90, 44)
        img = R.compose_map(cam, [("brunei", GOLD, .8)] + SAR_ALL[:4], glow=("brunei", (255, 200, 60), 1))
        def extra(o):
            x, y = P(cam, (114.35, 4.57))
            R.pill_label(o, x + 50, y + 30, "SERIA")
            R.year_pill(o, "1929"); R.timeline(o, 1929)
        props = [dict(type="derrick", gush=True, lon=114.35, lat=4.57, px=110)]
    elif n == 12:
        cam = Cam(109.6, 3.4, 2100, 24)
        img = R.compose_map(cam, [("malaysia", SOFTRED, .75), ("brunei", GOLD, .9)], glow=("brunei", (255, 200, 60), 1))
        def extra(o):
            x, y = P(cam, BSB)
            R.pill_label(o, *P(cam, (102.4, 2.6)), "MALAYSIA", dot=(222, 86, 74))
            R.pill_label(o, x, y + 40, "BRUNEI")
            R.year_pill(o, "1963"); R.timeline(o, 1963)
        props = [dict(type="flag", kind="malaysia", lon=102.4, lat=4.0, px=66),
                 dict(type="flag", kind="malaysia", lon=110.9, lat=1.6, px=66),
                 dict(type="flag", kind="brunei", lon=BSB[0] - 0.3, lat=BSB[1] - 0.4, px=56)]
    elif n == 13:
        cam = Cam(114.95, 4.55, 165, 44)
        img = R.compose_map(cam, [("malaysia", SOFTRED, .7), ("brunei", GOLD, .85)], glow=("brunei", (255, 200, 60), 1))
        def extra(o):
            R.glass_card(o, IMG, 180, 120, "5,765", "KM² — BRUNEI HARI INI")
            x, y = P(cam, (114.7, 4.6))
            R.pill_label(o, x, y + 40, "BRUNEI")
            R.ripple(o, *P(cam, LIMB), .6, color=(255, 140, 120))
            R.pill_label(o, *P(cam, (114.98, 4.3)), "LIMBANG", dot=(222, 86, 74))
            R.year_pill(o, "HARI INI"); R.timeline(o, 2026)
        props = [dict(type="coin", lon=114.55 + 0.05 * i, lat=4.62 + 0.03 * math.sin(i), z_km=4 + 3 * math.sin(i * 1.3) + i * 0.6, px=14, spin=1)
                 for i in range(8)] + [dict(type="flag", kind="brunei", lon=BSB[0], lat=BSB[1] - 0.03, px=70)]
    CAMS[n] = cam
    return img, props, extra

LINES = {
    1: ("0:00", "Brunei pernah hilang 97% tanah dia. Dan kebanyakan tanah tu, sekarang dalam Malaysia."),
    2: ("0:05", "Lima ratus tahun dulu, Brunei kuasai pesisir Borneo, sampai ke Sulu dan Luzon."),
    3: ("0:10", "Semuanya berubah bila seorang Inggeris datang. James Brooke."),
    4: ("0:13", "1841, dia tolong padamkan pemberontakan di Sarawak. Upahnya? Sarawak itu sendiri."),
    5: ("0:19", "1846, Labuan diserahkan kepada British."),
    6: ("0:22", "1877, Sabah diserahkan kepada dua saudagar Eropah."),
    7: ("0:26", "Keluarga Brooke terus mara, sungai demi sungai."),
    8: ("0:29", "1890, Charles Brooke sendiri naikkan bendera Sarawak di Limbang. Brunei terbelah dua."),
    10: ("0:35", "Dikepung Sarawak dari darat, nyaris hilang dari peta."),
    11: ("0:38", "Tapi 1929, minyak memancut di Seria."),
    12: ("0:42", "Bila Malaysia ditubuhkan, Brunei pilih untuk tak sertai."),
    13: ("0:45", "Hari ni, negara secebis ni antara yang terkaya di Asia. Tapi Limbang masih membelah Brunei."),
}
ORDER = [1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13]

THREE = None
def panel(n):
    global IMG, THREE
    img, props, extra = shot(n)
    if props:
        if THREE is None:
            import props3d; THREE = props3d.Three()
        import props3d
        img = props3d.composite(img, THREE.render(CAMS[n], props, t=0.3 + n * 0.17))
    IMG = img
    o = Overlay(img)
    if extra: extra(o)
    frame = o.image()
    cap_h = 150
    pan = np.full((640 + cap_h, 360, 3), 18, np.uint8); pan[:640] = frame
    oc = Overlay(pan)
    t, line = LINES[n]
    oc.c.drawString(f"SHOT {ORDER.index(n) + 1}", 14, 668, R.font(15), skia.Paint(AntiAlias=True, Color=skia.Color(255, 205, 80)))
    oc.c.drawString(t, 300, 668, R.font(13, False), skia.Paint(AntiAlias=True, Color=skia.Color(200, 200, 200)))
    for i, l in enumerate(textwrap.wrap(line, 40)):
        oc.c.drawString(l, 14, 694 + i * 19, R.font(14, False), skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    out = oc.image()
    cv2.imwrite(os.path.join(OUT, f"shot{n:02d}.png"), out[..., ::-1])
    return out

if __name__ == "__main__":
    import sys
    shots = [int(a) for a in sys.argv[1:]] or ORDER
    pans = {n: panel(n) for n in shots}
    if shots == ORDER:
        gap = 10
        import glob
        for f in glob.glob(os.path.join(OUT, "storyboard_*.jpg")): os.remove(f)
        for si, grp in enumerate([ORDER[:6], ORDER[6:]]):
            cols = min(3, len(grp)); rows = math.ceil(len(grp) / 3)
            ph, pw = pans[1].shape[:2]
            sheet = np.full((rows * ph + (rows + 1) * gap, cols * pw + (cols + 1) * gap, 3), 8, np.uint8)
            for i, n in enumerate(grp):
                r, c = divmod(i, 3)
                sheet[gap + r * (ph + gap):gap + r * (ph + gap) + ph, gap + c * (pw + gap):gap + c * (pw + gap) + pw] = pans[n]
            cv2.imwrite(os.path.join(OUT, f"storyboard_{si + 1}.jpg"), sheet[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("ok")
