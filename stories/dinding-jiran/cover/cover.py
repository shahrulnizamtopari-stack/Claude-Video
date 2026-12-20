"""Cover 1080x1920 for "Dinding Jiran".

Top: the neighbour, smug, with his kuaci. Bottom: Kak Ros, fed up, under the raw brick wall.
Plates are clean 1080p frames from the film (no captions), rendered into ../out/plates/ by plates.py.
Text stays inside the middle 3:4 area (y 240..1680) so the profile grid crop keeps it.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HERE = Path(__file__).parent
PLATES = HERE.parent / "out" / "plates"
FONT = HERE.parents[2] / "animation-engine" / "engine" / "fonts" / "Fredoka.ttf"
W, H = 1080, 1920
SEAM = 880
YELLOW, RED, INK, WHITE = (255, 208, 40), (230, 45, 45), (20, 16, 30), (255, 255, 255)


def font(size, weight=b"Bold"):
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_name(weight)
    return f


def panel(name, top, height, bright, sat):
    im = Image.open(PLATES / name).convert("RGB")
    im = im.crop((0, top, W, top + height))
    im = ImageEnhance.Brightness(im).enhance(bright)
    return ImageEnhance.Color(im).enhance(sat)


def outlined(d, xy, text, f, fill, stroke=14, anchor="mm"):
    d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=INK)


def pill(img, cx, cy, text, f, bg, fg, rot=0):
    pad_x, pad_y = 34, 16
    x0, y0, x1, y1 = f.getbbox(text, anchor="lt")
    w, h = x1 - x0 + 2 * pad_x, y1 - y0 + 2 * pad_y
    layer = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((12, 12, 12 + w, 12 + h), radius=h // 2, fill=bg, outline=INK, width=6)
    d.text((12 + pad_x - x0, 12 + pad_y - y0), text, font=f, fill=fg, anchor="lt")
    layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


def main():
    tilt = 70  # the seam drops this much from right to left of the centre
    img = Image.new("RGBA", (W, H), INK + (255,))
    img.paste(panel("smug.png", 200, SEAM + tilt, 1.15, 1.15), (0, 0))  # neighbour: "suka hati lah"
    bottom = panel("korang.png", 760, H - SEAM + tilt, 1.15, 1.15)  # Ros under the unplastered wall
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon([(0, SEAM + tilt), (W, SEAM - tilt), (W, H), (0, H)], fill=255)
    layer = Image.new("RGB", (W, H))
    layer.paste(bottom, (0, SEAM - tilt))
    img.paste(layer, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.line([(0, SEAM + tilt), (W, SEAM - tilt)], fill=INK, width=140)

    band = Image.new("RGBA", (W + 200, 200), (0, 0, 0, 0))
    ImageDraw.Draw(band).text(((W + 200) / 2, 100), "SEBELAH LICIN, SEBELAH BATA", font=font(74), fill=YELLOW,
                              anchor="mm")
    band = band.rotate(np.degrees(np.arctan2(2 * tilt, W)), resample=Image.BICUBIC, expand=True)
    img.alpha_composite(band, (int(W / 2 - band.width / 2), int(SEAM - band.height / 2)))

    outlined(d, (W / 2, 1640), "DINDING JIRAN", font(124), WHITE, 16)
    pill(img, 300, 300, '"SUKA HATI LAH!"', font(56), RED, WHITE, rot=4)
    pill(img, 300, 1080, "TAK PLASTER?!", font(52), YELLOW, INK, rot=-4)

    img.convert("RGB").save(HERE / "cover.png")
    img.convert("RGB").save(HERE / "cover.jpg", quality=92)


if __name__ == "__main__":
    main()
