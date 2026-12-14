"""cover.py - 1080x1920 cover: dark map, Malaysia lit gold, Singapore red, mono kicker, heavy headline, gold number, pill tags."""
import os
import numpy as np, cv2, skia
import render as R

W, H = 1080, 1920
m3 = np.maximum.reduce([R.M[k] for k in ("malaya", "sabah", "sarawak")])
cam = R.Cam(109.6, 0.4, 2350, 20, 0, W=W, H=H)
img = R.compose_map(cam, [(m3, R.GOLD, 0.95), ("singapura", (230, 40, 60), 1.0), ("brunei", R.CREAM, 0.6)],
                    glow=(m3, (255, 200, 60), 1.6), cloud_t=0.0)
f = img.astype(np.float32)
col = np.maximum(cam.warp(m3), cam.warp(R.M["singapura"])).astype(np.float32)[..., None] / 255
gray = f.mean(-1, keepdims=True)
dark = (f * 0.55 + gray * 0.45) * 0.42
f = dark * (1 - col * 0.75) + f * col * 0.75
yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
f *= np.clip(1.0 - np.clip((yy - 0.5) / 0.28, 0, 1) * 0.92, 0, 1)
f *= np.clip(1.0 - np.clip((0.12 - yy) / 0.12, 0, 1) * 0.6, 0, 1)
img = np.clip(f, 0, 255).astype(np.uint8)
img = R.ground_text(img, cam, "Sarawak", 112.6, 2.1, 95, 0.85)
img = R.ground_text(img, cam, "Sabah", 117.0, 5.3, 85, 0.85)
img = R.ground_text(img, cam, "Malaya", 102.3, 4.6, 95, 0.85)

o = R.Overlay(img); c = o.c
INTER_BLACK = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/Inter-Black.otf")
MONO = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")
SERIF_BI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-BoldItalic.ttf")
EMOJI = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")
P = lambda *col: skia.Paint(AntiAlias=True, Color=skia.Color(*col))

# Singapore marker
sx, sy = cam.ll(103.82, 1.35)
for r, a in ((46, 60), (30, 110)):
    c.drawCircle(sx, sy, r, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=skia.Color(255, 70, 80, a)))
c.drawCircle(sx, sy, 12, P(255, 70, 80))

def centre(text, font, y, paint, track=0.0, shadow=0):
    w = R.tracked_width(text, font, track); x = (W - w) / 2
    if shadow: R.draw_tracked(c, text, x, y + 6, font, track, R._shadow(200, shadow))
    R.draw_tracked(c, text, x, y, font, track, paint)
    return x, w

fk = skia.Font(MONO, 38)
x, w = centre("SEJARAH MALAYSIA · 1963–1965", fk, 330, P(235, 230, 225), track=8)
c.drawCircle(x - 32, 317, 11, P(235, 40, 60))

fb = skia.Font(INTER_BLACK, 150)
centre("MALAYSIA", fb, 1130, P(255, 255, 255), track=-4, shadow=18)
fr = skia.Font(INTER_BLACK, 80)
label = "ASAL CUMA HIDUP"
lw = R.tracked_width(label, fr, -1)
bx0, by0 = (W - lw) / 2 - 30, 1172
c.drawRect(skia.Rect(bx0, by0, bx0 + lw + 60, by0 + 112), skia.Paint(AntiAlias=True, Color=skia.Color(225, 30, 55), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)))
c.drawRect(skia.Rect(bx0, by0, bx0 + lw + 60, by0 + 112), P(225, 30, 55))
R.draw_tracked(c, label, (W - lw) / 2, by0 + 84, fr, -1, P(255, 255, 255))
fn = skia.Font(SERIF_BI, 250)
centre("23 bulan", fn, 1530, P(255, 204, 64), shadow=24)

def pill_w(text, emoji, fs=31):
    return R.tracked_width(text, skia.Font(INTER_BLACK, fs), 0) + 44 + ((skia.Font(EMOJI, fs).measureText(emoji) + 10) if emoji else 0)

def pill(x, y, text, fill, emoji=None, fs=31):
    font = skia.Font(INTER_BLACK, fs); ef = skia.Font(EMOJI, fs)
    w, h = pill_w(text, emoji, fs), fs + 34
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x, y, x + w, y + h), 12, 12), P(*fill))
    tx = x + 22
    if emoji:
        c.drawString(emoji, tx, y + h / 2 + fs * 0.36, ef, P(255, 255, 255)); tx += ef.measureText(emoji) + 10
    R.draw_tracked(c, text, tx, y + h / 2 + fs * 0.36, font, 0, P(20, 20, 20) if fill[1] > 150 else P(255, 255, 255))
    return w

tags = [("16.9.1963", (255, 204, 64), "\U0001F91D"), ("9.8.1965", (255, 204, 64), "✂️"), ("SIAPA PUTUSKAN?", (225, 30, 55), None)]
ws_ = [pill_w(t, e) for t, _, e in tags]
gap = 12; x = (W - sum(ws_) - gap * (len(ws_) - 1)) / 2
for (t, fill, e), w in zip(tags, ws_):
    pill(x, 1600, t, fill, e); x += w + gap

out = o.image()
cv2.imwrite(os.path.join(R.geo.HERE, "Malaysia 23 Bulan cover.png"), out[..., ::-1])
print("ok")
