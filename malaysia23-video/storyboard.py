"""storyboard.py - one still per shot from the real animation (map + 3D props + overlays) with its VO line, in 3-wide sheets."""
import os, math, textwrap, glob
import numpy as np, cv2, skia
import render as R
import video, anim

OUT = os.path.join(R.geo.HERE, "storyboard"); os.makedirs(OUT, exist_ok=True)

SHOTS = [
    ("hilang", 0.5, "Hook", "Malaysia yang asal cuma hidup 23 bulan. Lepas tu, satu negeri hilang dari peta Malaysia."),
    ("lima1", 0.3, "Rancangan British", "1963, British nak lepaskan jajahan dia. Rancangannya: satu negara baru, lima wilayah."),
    ("minyak", 0.7, "Brunei tarik diri", "Tapi Brunei tarik diri saat akhir. Antara sebabnya, minyak dan kedudukan Sultan."),
    ("malaysia3", 0.1, "16 September 1963", "16 September 1963. Malaya, Singapura, Sabah dan Sarawak bergabung. Lahirlah Malaysia."),
    ("konfrontasi", 0.3, "Konfrontasi", "Tapi baru lahir, dah diserang. Indonesia lancarkan Konfrontasi."),
    ("sabah2", 0.3, "Tuntutan Filipina", "Filipina tuntut Sabah."),
    ("mendarat", 0.3, "Payung terjun di Johor", "Askar payung terjun Indonesia sampai mendarat di Johor."),
    ("politik", 0.2, "Retak dalam", "Dalam rumah pun bergolak. Kuala Lumpur dan Singapura bertelagah soal politik dan ekonomi."),
    ("terkorban", 0.05, "Rusuhan 1964", "Dua rusuhan kaum di Singapura. 36 orang terkorban."),
    ("perit", 0.2, "Keputusan di London", "Jun 1965, Tunku terlantar sakit di London. Di situ dia buat keputusan paling perit."),
    ("kamera", 0.2, "9 Ogos 1965", "Parlimen luluskan sebulat suara. Di Singapura, Lee Kuan Yew menangis depan kamera."),
    ("malaysia4", 0.4, "Penutup", "Lima wilayah dirancang. Empat bergabung. Tiga yang kekal sampai hari ni. Itulah Malaysia yang kita kenal."),
]

def key_time(word, dt):
    from align import ws
    names = {"malaysia3": ("Malaysia", 3), "sabah2": ("Sabah", 2), "malaysia4": ("Malaysia", 4), "lima1": ("lima", 1)}
    w, n = names.get(word, (word, 1))
    return ws(w, n) + dt

def panel(i, t, title, line):
    frame = video.frame((t, 360, 640, 4))
    cap_h = 150
    pan = np.full((640 + cap_h, 360, 3), 18, np.uint8); pan[:640] = frame
    oc = R.Overlay(pan)
    oc.c.drawString(f"SHOT {i + 1} · {title.upper()}", 14, 668, R.font(13), skia.Paint(AntiAlias=True, Color=skia.Color(255, 205, 80)))
    oc.c.drawString(f"{int(t // 60)}:{t % 60:04.1f}", 306, 668, R.font(12, False), skia.Paint(AntiAlias=True, Color=skia.Color(200, 200, 200)))
    for k, l in enumerate(textwrap.wrap(line, 40)):
        oc.c.drawString(l, 14, 694 + k * 19, R.font(14, False), skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    out = oc.image()
    cv2.imwrite(os.path.join(OUT, f"shot{i + 1:02d}.png"), out[..., ::-1])
    return out

if __name__ == "__main__":
    video._init()
    pans = [panel(i, key_time(w, dt), title, line) for i, (w, dt, title, line) in enumerate(SHOTS)]
    video._three.close()
    for f in glob.glob(os.path.join(OUT, "storyboard_*.jpg")): os.remove(f)
    gap = 10; ph, pw = pans[0].shape[:2]
    for si in range(0, len(pans), 6):
        grp = pans[si:si + 6]; rows = math.ceil(len(grp) / 3)
        sheet = np.full((rows * ph + (rows + 1) * gap, 3 * pw + 4 * gap, 3), 8, np.uint8)
        for i, p in enumerate(grp):
            r, c = divmod(i, 3)
            sheet[gap + r * (ph + gap):gap + r * (ph + gap) + ph, gap + c * (pw + gap):gap + c * (pw + gap) + pw] = p
        cv2.imwrite(os.path.join(OUT, f"storyboard_{si // 6 + 1}.jpg"), sheet[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("ok")
