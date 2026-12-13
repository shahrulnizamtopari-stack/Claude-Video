"""storyboard.py - one still per shot (real engine + three.js props + documentary overlays) + caption, in contact sheets."""
import os, math, textwrap
import numpy as np, cv2, skia
import render as R, geo
from render import Cam, GOLD, RED, CREAM

OUT = os.path.join(geo.HERE, "storyboard"); os.makedirs(OUT, exist_ok=True)
AMBER = (236, 190, 90)
UKPINK = (214, 118, 140)          # British Empire pink, as on period maps
FRBLUE = (88, 108, 196)           # French Indochina blue
B, PAKNAM, ANGKOR = geo.BANGKOK, geo.PAKNAM, geo.ANGKOR

SCRIPT = [
    "Thailand satu-satunya negara Asia Tenggara yang tak pernah dijajah.",
    "Tapi untuk kekal bebas, Siam lepaskan tanah hampir seluas Malaysia.",
    "Dan sebahagian tanah tu, sekarang dalam Malaysia.",
    "1893. Dua kapal perang Perancis rempuh muara Chao Phraya,",
    "dan halakan meriam ke Bangkok. Raja Chulalongkorn tak ada pilihan.",
    "Siam serahkan tebing timur Sungai Mekong. Hari ni, itulah Laos.",
    "Tiga tahun kemudian, British dan Perancis berjanji. Lembah Chao Phraya tak boleh disentuh. Siam jadi penampan antara dua empayar.",
    "Tapi tanah di pinggir, masih boleh diambil. 1904, tebing barat Mekong.",
    "1907, Battambang dan Siem Reap, tempat Angkor Wat berdiri.",
    "1909, giliran British. Kedah, Perlis, Kelantan dan Terengganu diserahkan. Sebagai ganti, Siam dapat pinjaman untuk bina landasan kereta api. Patani kekal dalam Siam.",
    "Lebih 300,000 kilometer persegi terlepas. Tapi Bangkok tak pernah jatuh.",
    "Dan kalau bukan sebab perjanjian tu, Kedah dan Kelantan mungkin masih dalam Thailand hari ni.",
]
# rough start times before the VO exists: ~2.55 words per second
_w = [len(s.split()) for s in SCRIPT]
START = [sum(_w[:i]) / 2.55 for i in range(len(SCRIPT))]

def tag(o, cam, ll, text, px, accent=(255, 255, 255)):
    x, y = cam.ll(*ll)
    if x is not None: R.place_label(o, x, y - px - 4, text, pin=False, accent=accent)

def label(o, cam, ll, text, accent=(255, 255, 255), dx=0, dy=0, pin=True):
    x, y = cam.ll(*ll)
    if x is not None: R.place_label(o, x + dx, y + dy, text, accent=accent, pin=pin)

def colonies(alpha=0.5):
    return [("burma", UKPINK, alpha), ("malaya_brit", UKPINK, alpha), ("indochina", FRBLUE, alpha)]

CAMS = {}
def shot(n):
    st = dict(layers=[], glow=None, river_glow=())
    props = []; grd = []; past = 1.0; flash = 0.0
    def extra(o): pass
    if n == 1:
        cam = Cam(101.8, 13.2, 2300, 18, 0)
        st.update(layers=colonies(0.55) + [("siam_old", GOLD, 0.6)], glow=("siam_old", (255, 200, 60), 0.9))
        props = [dict(type="flag", kind="siam", lon=B[0], lat=B[1], px=58),
                 dict(type="flag", kind="uk", lon=96.2, lat=19.5, px=48), dict(type="flag", kind="france", lon=106.6, lat=12.0, px=48)]
        grd = [("Siam", 100.6, 15.8, 0.055, False), ("Burma", 96.0, 21.5, 0.04, False), ("Indochina", 106.2, 14.8, 0.035, False)]
        def extra(o):
            R.stat_card(o, o.W / 2, 128, "Tak dijajah", "satu-satunya di asia tenggara")
            R.year_title(o, "1893"); R.timeline2(o, 1893)
    elif n == 2:
        cam = Cam(101.8, 13.2, 2300, 18, 0)
        st.update(layers=colonies(0.35) + [("thailand", GOLD, 0.55), ("lost", RED, 0.75)], glow=("lost", (255, 90, 60), 1.0))
        grd = [("Siam", 100.6, 15.8, 0.055, False)]
        def extra(o):
            R.stat_card(o, o.W / 2, 128, "310,000 km²", "anggaran · hampir seluas malaysia")
            R.year_title(o, "1893–1909"); R.timeline2(o, 1909)
    elif n == 3:
        cam = Cam(101.6, 4.6, 760, 24, 0)
        st.update(layers=[("malaysia", CREAM, 0.25), ("malay4", RED, 0.7)], glow=("malay4", (255, 90, 60), 1.0))
        grd = [("Kedah", 100.65, 5.85, 0.032, False), ("Kelantan", 101.95, 5.45, 0.03, False), ("Terengganu", 103.05, 4.55, 0.028, False),
               ("Selat Melaka", 99.6, 3.6, 0.03, True)]
        def extra(o):
            label(o, cam, (100.2, 6.47), "Perlis", accent=CREAM)
            R.year_title(o, "Hari ini"); R.timeline2(o, 2026)
        past = 0.0
    elif n == 4:
        cam = Cam(100.584, 13.575, 7, 56, 4)
        st.update(river_glow=[("riv_chao", 0.6)])
        props = [dict(type="gunboat", lon=100.5862, lat=13.585, px=78, abs_yaw=-10, fire=True),
                 dict(type="gunboat", lon=100.5893, lat=13.553, px=70, abs_yaw=-5)]
        grd = [("Teluk Siam", 100.60, 13.47, 0.06, True)]
        def extra(o):
            label(o, cam, PAKNAM, "Kubu Paknam", accent=AMBER, dx=-70)
            R.year_title(o, "1893"); R.timeline2(o, 1893)
        flash = 0.15
    elif n == 5:
        cam = Cam(100.497, 13.742, 4.2, 50, 0)
        st.update(river_glow=[("riv_chao", 0.5)])
        props = [dict(type="person", char="king", pose="stand", lon=B[0] - 0.006, lat=B[1] + 0.004, px=72, yaw_deg=10),
                 dict(type="gunboat", lon=100.4925, lat=13.7395, px=46, abs_yaw=-60, fire=False),
                 dict(type="flag", kind="siam", lon=B[0] - 0.011, lat=B[1] + 0.002, px=62)]
        def extra(o):
            tag(o, cam, (B[0] - 0.006, B[1] + 0.004), "Raja Chulalongkorn", 72, AMBER)
            label(o, cam, (B[0] - 0.012, B[1] - 0.008), "Bangkok", accent=CREAM)
            R.year_title(o, "1893"); R.timeline2(o, 1893)
    elif n == 6:
        cam = Cam(103.4, 16.6, 1250, 30, 0)
        st.update(layers=[("thailand", GOLD, 0.45), ("east_bank", RED, 0.7), ("west_bank", GOLD, 0.45), ("cam1907", GOLD, 0.45)],
                  glow=("east_bank", (255, 90, 60), 1.0), river_glow=[("riv_mekong", 1.0)])
        props = [dict(type="flag", kind="france", lon=105.3, lat=16.6, px=56)]
        grd = [("Laos", 104.2, 18.6, 0.06, False), ("Siam", 101.4, 15.2, 0.05, False)]
        def extra(o):
            R.stat_card(o, o.W / 2, 128, "Tebing timur", "sungai mekong → perancis")
            R.year_title(o, "1893"); R.timeline2(o, 1893)
    elif n == 7:
        cam = Cam(101.0, 16.2, 1700, 26, 0)
        st.update(layers=colonies(0.6) + [("laos", FRBLUE, 0.55), ("thailand", GOLD, 0.35), ("menam", GOLD, 0.55)],
                  glow=("menam", (255, 236, 170), 1.2))
        props = [dict(type="flag", kind="uk", lon=96.6, lat=19.0, px=54), dict(type="flag", kind="france", lon=105.0, lat=17.0, px=54),
                 dict(type="flag", kind="siam", lon=100.4, lat=15.6, px=50)]
        grd = [("Burma", 96.0, 21.5, 0.04, False), ("Laos", 103.8, 19.4, 0.04, False)]
        def extra(o):
            R.stat_card(o, o.W / 2, 128, "Penampan", "lembah chao phraya dilindungi")
            R.year_title(o, "1896"); R.timeline2(o, 1896)
    elif n == 8:
        cam = Cam(102.6, 16.8, 950, 30, 0)
        st.update(layers=[("east_bank", FRBLUE, 0.55), ("thailand", GOLD, 0.45), ("west_bank", RED, 0.75), ("cam1907", GOLD, 0.45)],
                  glow=("west_bank", (255, 90, 60), 1.0), river_glow=[("riv_mekong", 0.8)])
        grd = [("Laos", 104.0, 18.9, 0.05, False)]
        def extra(o):
            label(o, cam, (101.6, 18.4), "Sainyabuli", accent=CREAM)
            label(o, cam, (105.6, 14.6), "Champasak", accent=CREAM, dx=-40)
            R.year_title(o, "1904"); R.timeline2(o, 1904)
    elif n == 9:
        cam = Cam(103.4, 13.2, 300, 38, 0)
        st.update(layers=[("indochina", FRBLUE, 0.5), ("thailand", GOLD, 0.45), ("cam1907", RED, 0.7)], glow=("cam1907", (255, 90, 60), 1.0))
        props = [dict(type="angkor", lon=ANGKOR[0], lat=ANGKOR[1], px=58), dict(type="flag", kind="france", lon=103.0, lat=13.6, px=46)]
        grd = [("Tonle Sap", 104.0, 12.75, 0.035, True)]
        def extra(o):
            label(o, cam, (103.2, 13.1), "Battambang", accent=CREAM)
            tag(o, cam, ANGKOR, "Angkor Wat", 58, AMBER)
            R.year_title(o, "1907"); R.timeline2(o, 1907)
    elif n == 10:
        cam = Cam(101.5, 5.9, 560, 30, 0)
        st.update(layers=[("malaya_brit", UKPINK, 0.5), ("thailand", GOLD, 0.45), ("patani", GOLD, 0.55), ("malay4", RED, 0.7)],
                  glow=("malay4", (255, 90, 60), 1.0))
        props = [dict(type="flag", kind="uk", lon=geo.ALOR_SETAR[0], lat=geo.ALOR_SETAR[1], px=52),
                 dict(type="flag", kind="uk", lon=geo.KOTA_BHARU[0], lat=geo.KOTA_BHARU[1], px=52),
                 dict(type="train", lon=100.55, lat=7.35, px=20, abs_yaw=170)]
        grd = [("Kedah", 100.7, 5.75, 0.034, False), ("Kelantan", 101.95, 5.4, 0.034, False), ("Terengganu", 103.0, 4.6, 0.03, False)]
        def extra(o):
            label(o, cam, geo.PATANI, "Patani", accent=AMBER)
            R.stat_card(o, o.W / 2, 128, "4 negeri", "ke british, 1909")
            R.year_title(o, "1909"); R.timeline2(o, 1909)
    elif n == 11:
        cam = Cam(101.8, 13.2, 2300, 18, 0)
        st.update(layers=colonies(0.35) + [("thailand", GOLD, 0.6), ("lost", RED, 0.65)], glow=("thailand", (255, 200, 60), 1.4))
        props = [dict(type="flag", kind="siam", lon=B[0], lat=B[1], px=60)]
        def extra(o):
            label(o, cam, B, "Bangkok", accent=AMBER, dx=-60, dy=30, pin=False)
            R.stat_card(o, o.W / 2, 128, "300,000+ km²", "terlepas, tapi bangkok tak jatuh")
            R.year_title(o, "1909"); R.timeline2(o, 1909)
    elif n == 12:
        cam = Cam(101.4, 5.4, 640, 26, 0); past = 0.0
        st.update(layers=[("malaysia", (232, 214, 170), 0.35), ("thailand", (120, 150, 210), 0.25), ("malay4", GOLD, 0.6)],
                  glow=("malay4", (255, 200, 60), 1.2))
        props = [dict(type="flag", kind="malaysia", lon=101.9, lat=5.4, px=60), dict(type="flag", kind="thailand", lon=100.6, lat=6.9, px=56)]
        grd = [("Kedah", 100.65, 5.85, 0.032, False), ("Kelantan", 102.15, 5.0, 0.032, False), ("Thailand", 101.3, 6.75, 0.034, False)]
        def extra(o):
            R.stat_card(o, o.W / 2, 128, "1909", "perjanjian yang ubah sempadan")
            R.year_title(o, "Hari ini"); R.timeline2(o, 2026)
    CAMS[n] = cam
    img = R.compose_map(cam, st["layers"], glow=st["glow"], river_glow=st["river_glow"], cloud_t=n * 0.3)
    wkm = cam.km_per_px * cam.W
    for text, lon, lat, h, serif in grd:
        img = R.ground_text(img, cam, text, lon, lat, wkm * h, 0.85, serif=serif, track=0.06 if serif else 0.35)
    return img, props, extra, past, flash

ORDER = list(range(1, 13))
THREE = None
def panel(n):
    global THREE
    img, props, extra, past, flash = shot(n)
    if props:
        import props3d
        if THREE is None: THREE = props3d.Three()
        pp = []
        for p in props:
            q = dict(p)
            if q.get("type") == "person" and "char" in q: q.update(props3d.CHAR[q.pop("char")])
            pp.append(q)
        img = props3d.composite(img, THREE.render(CAMS[n], pp, t=0.3 + n * 0.17))
    img = R.grade(img, past, flash)
    o = R.Overlay(img)
    extra(o)
    frame = o.image()
    cap_h = 170
    pan = np.full((640 + cap_h, 360, 3), 18, np.uint8); pan[:640] = frame
    oc = R.Overlay(pan)
    line, t = SCRIPT[n - 1], START[n - 1]
    oc.c.drawString(f"SHOT {n}", 14, 668, R.font(15), skia.Paint(AntiAlias=True, Color=skia.Color(255, 205, 80)))
    oc.c.drawString(f"~{int(t // 60)}:{int(t % 60):02d}", 296, 668, R.font(13, False), skia.Paint(AntiAlias=True, Color=skia.Color(200, 200, 200)))
    for i, l in enumerate(textwrap.wrap(line, 40)[:6]):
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
        for si, grp in enumerate([ORDER[:6], ORDER[6:]]):
            cols = 3; rows = math.ceil(len(grp) / 3)
            ph, pw = pans[grp[0]].shape[:2]
            sheet = np.full((rows * ph + (rows + 1) * gap, cols * pw + (cols + 1) * gap, 3), 8, np.uint8)
            for i, n in enumerate(grp):
                r, c = divmod(i, 3)
                sheet[gap + r * (ph + gap):gap + r * (ph + gap) + ph, gap + c * (pw + gap):gap + c * (pw + gap) + pw] = pans[n]
            cv2.imwrite(os.path.join(OUT, f"storyboard_{si + 1}.jpg"), sheet[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("ok")
