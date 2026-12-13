"""cover.py - 1080x1920 cover in the channel's style: dark map, mono kicker, heavy headline, gold number, pill tags."""
import numpy as np, cv2, skia
import render as R

W, H = 1080, 1920
R.CLOUDS = np.zeros_like(R.CLOUDS)   # no clouds on the cover
cam = R.Cam(101.6, 9.6, 2050, 16, 0, W=W, H=H)
img = R.compose_map(cam, [("thailand", R.GOLD, 0.75), ("lost", (225, 45, 70), 0.8)],
                    glow=("lost", (255, 90, 60), 1.6), cloud_t=0.0, river_glow=[("riv_mekong", 0.5)], today=0.0)
f = img.astype(np.float32)
col = np.maximum(R._mw(cam, "thailand"), R._mw(cam, "lost")).astype(np.float32)[..., None] / 255
gray = f.mean(-1, keepdims=True)
dark = (f * 0.55 + gray * 0.45) * 0.42
f = dark * (1 - col * 0.8) + f * col * 0.8
yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
f *= np.clip(1.0 - np.clip((yy - 0.5) / 0.28, 0, 1) * 0.92, 0, 1)
f *= np.clip(1.0 - np.clip((0.12 - yy) / 0.12, 0, 1) * 0.6, 0, 1)
img = np.clip(f, 0, 255).astype(np.uint8)
img = R.ground_text(img, cam, "Siam", 100.7, 15.6, 70, 0.85)
img = R.ground_text(img, cam, "Laos", 103.6, 19.0, 55, 0.8)

o = R.Overlay(img); c = o.c
INTER_BLACK = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-Black.otf")
MONO = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")
SERIF_BI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-BoldItalic.ttf")
EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
P = lambda *col: skia.Paint(AntiAlias=True, Color=skia.Color(*col))

def centre(text, font, y, paint, track=0.0, shadow=0):
    w = R.tracked_width(text, font, track); x = (W - w) / 2
    if shadow: R.draw_tracked(c, text, x, y + 6, font, track, R._shadow(200, shadow))
    R.draw_tracked(c, text, x, y, font, track, paint)
    return x, w

def fit(text, face, size, track, maxw):
    while R.tracked_width(text, skia.Font(face, size), track) > maxw: size -= 2
    return skia.Font(face, size)

fk = skia.Font(MONO, 40)
x, w = centre("SEJARAH SIAM · 1893–1909", fk, 200, P(235, 230, 225), track=9)
c.drawCircle(x - 34, 186, 11, P(235, 40, 60))

fb = fit("THAILAND", INTER_BLACK, 170, -3, 980)
centre("THAILAND", fb, 1110, P(255, 255, 255), track=-3, shadow=18)
fr = skia.Font(INTER_BLACK, 80)
label = "TAK PERNAH DIJAJAH"
lw = R.tracked_width(label, fr, -1)
bx0, by0 = (W - lw) / 2 - 34, 1160
c.drawRect(skia.Rect(bx0, by0, bx0 + lw + 68, by0 + 112), skia.Paint(AntiAlias=True, Color=skia.Color(225, 30, 55), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)))
c.drawRect(skia.Rect(bx0, by0, bx0 + lw + 68, by0 + 112), P(225, 30, 55))
R.draw_tracked(c, label, (W - lw) / 2, by0 + 84, fr, -1, P(255, 255, 255))
fu = skia.Font(SERIF_BI, 80)
uw = R.tracked_width("km² hilang", fu, 0)
fn = fit("310,000", SERIF_BI, 230, 0, 1000 - uw - 24)
nw = R.tracked_width("310,000", fn, 0)
x0 = (W - nw - 24 - uw) / 2
R.draw_tracked(c, "310,000", x0, 1536, fn, 0, R._shadow(200, 24))
R.draw_tracked(c, "310,000", x0, 1530, fn, 0, P(255, 204, 64))
R.draw_tracked(c, "km² hilang", x0 + nw + 24, 1530, fu, 0, P(255, 204, 64))

def pill_w(text, emoji, fs=31):
    return R.tracked_width(text, skia.Font(INTER_BLACK, fs), 0) + 44 + ((skia.Font(EMOJI, fs).measureText(emoji) + 10) if emoji else 0)

def pill(x, y, text, fill, emoji=None, fs=31):
    font = skia.Font(INTER_BLACK, fs); ef = skia.Font(EMOJI, fs)
    w, h = pill_w(text, emoji, fs), fs + 34
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, y, x + w, y + h), 12, 12), P(*fill))
    tx = x + 22
    if emoji:
        c.drawString(emoji, tx, y + h / 2 + fs * 0.36, ef, P(255, 255, 255)); tx += ef.measureText(emoji) + 10
    dark_text = fill[1] > 150
    R.draw_tracked(c, text, tx, y + h / 2 + fs * 0.36, font, 0, P(20, 20, 20) if dark_text else P(255, 255, 255))
    return w

tags = [("1893", (255, 204, 64), "\u2693"), ("1909", (255, 204, 64), "\U0001F682"), ("KEDAH DULU SIAM?", (225, 30, 55), None)]
ws_ = [pill_w(t, e) for t, _, e in tags]
gap = 12; x = (W - sum(ws_) - gap * (len(ws_) - 1)) / 2
for (t, fill, e), w in zip(tags, ws_):
    pill(x, 1640, t, fill, e); x += w + gap

out = o.image()
cv2.imwrite("Siam Tak Dijajah cover.png", out[..., ::-1])
print("ok")
