# Cut the face out of a photo and stick it, cartoon-style, on the headless runner frame (cover).
# usage: python3 tools/bobblehead.py photo.jpg frame.png out.png cx cy height [rot]
import sys
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw
ph, fr, out = sys.argv[1:4]; cx, cy, hh = map(float, sys.argv[4:7]); rot = float(sys.argv[7]) if len(sys.argv) > 7 else 0
im = Image.open(ph).convert("RGB"); w, h = im.size
# face + hair window (photo is a centred head-and-shoulders portrait)
box = (int(.27 * w), int(.0 * h), int(.73 * w), int(.47 * h)); f = im.crop(box)
k = hh / f.size[1]; f = f.resize((int(f.size[0] * k), int(hh)), Image.LANCZOS)
# cartoon finish: smooth skin, a bit more colour and contrast, sharpen edges
f = f.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.SMOOTH_MORE)
f = ImageEnhance.Color(f).enhance(1.25); f = ImageEnhance.Contrast(f).enhance(1.12); f = f.filter(ImageFilter.UnsharpMask(3, 120, 2))
a = np.asarray(f).astype(float); H_, W_ = a.shape[:2]
bg = np.median(np.concatenate([a[:6, :6].reshape(-1, 3), a[:6, -6:].reshape(-1, 3)]), axis=0)
d = np.sqrt(((a - bg) ** 2).sum(-1))
# backdrop = backdrop-coloured pixels CONNECTED to the frame edge (flood fill), so light skin is never cut
cand = d < 34; reg = np.zeros_like(cand); reg[0, :] = cand[0, :]; reg[:, 0] = cand[:, 0]; reg[:, -1] = cand[:, -1]
while True:   # grow the edge seeds through backdrop-coloured pixels (connected region only)
    g2 = np.asarray(Image.fromarray(reg.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0
    nr = g2 & cand
    if (nr == reg).all(): break
    reg = nr
m_bg = (~reg).astype(np.uint8) * 255
m_bg = np.asarray(Image.fromarray(m_bg).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.5))) / 255
yy, xx = np.mgrid[0:H_, 0:W_]; e = ((xx - W_ / 2) / (W_ * .44)) ** 2 + ((yy - H_ * .5) / (H_ * .52)) ** 2
m_el = np.clip((1.0 - e) / 0.08, 0, 1)                                                   # soft oval (cuts the collar)
m = Image.fromarray((m_bg * m_el * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
face = f.convert("RGBA"); face.putalpha(m)
# sticker outline: dark stroke + red glow behind the face
pad = 30; can = Image.new("RGBA", (W_ + 2 * pad, H_ + 2 * pad), (0, 0, 0, 0))
mm = Image.new("L", can.size, 0); mm.paste(m, (pad, pad))
glow = mm.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(10))
can.paste(Image.new("RGBA", can.size, (228, 34, 27, 255)), (0, 0), glow.point(lambda v: int(v * .8)))
stroke = mm.filter(ImageFilter.MaxFilter(9)); can.paste(Image.new("RGBA", can.size, (17, 16, 18, 255)), (0, 0), stroke)
can.alpha_composite(face, (pad, pad))
can = can.rotate(rot, resample=Image.BICUBIC, expand=True)
base = Image.open(fr).convert("RGBA"); base.alpha_composite(can, (int(cx - can.size[0] / 2), int(cy - can.size[1] / 2)))
base.convert("RGB").save(out); print("ok", can.size)
