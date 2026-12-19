"""Text graphics for "Dinding Jiran", laid over the engine render with ffmpeg.

Usage: python overlay.py <clean.mp4> <out.mp4>
Each card is a full-frame transparent PNG (1080x1920) shown between two voiceover times with a short fade.
Cards stay in the top band, clear of the word captions (about 68% down) and the bottom UI.
"""

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
FONT = HERE.parents[1] / "animation-engine" / "engine" / "fonts" / "Fredoka.ttf"
W, H = 1080, 1920
INK, WHITE, YELLOW, RED, PINK, GREY = (22, 18, 32), (255, 255, 255), (255, 208, 40), (232, 52, 60), (236, 120, 160), (90, 90, 100)


def font(size, weight=b"Bold"):
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_name(weight)
    return f


def text_size(f, s):
    x0, y0, x1, y1 = f.getbbox(s)
    return x1 - x0, y1 - y0, x0, y0


def pill(d, cx, cy, s, f, bg, fg, pad=(36, 18), border=6):
    w, h, x0, y0 = text_size(f, s)
    box = (cx - w / 2 - pad[0], cy - h / 2 - pad[1], cx + w / 2 + pad[0], cy + h / 2 + pad[1])
    d.rounded_rectangle(box, radius=(box[3] - box[1]) / 2, fill=bg, outline=INK, width=border)
    d.text((cx - w / 2 - x0, cy - h / 2 - y0), s, font=f, fill=fg)
    return box


def card(lines, chip, chip_bg, top=250):
    """A white card with a coloured chip on top and wrapped lines."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(58, b"SemiBold")
    lh = 72
    h = 70 + lh * len(lines) + 40
    box = (90, top, W - 90, top + h)
    d.rounded_rectangle((box[0] + 10, box[1] + 12, box[2] + 10, box[3] + 12), radius=36, fill=(0, 0, 0, 90))
    d.rounded_rectangle(box, radius=36, fill=WHITE, outline=INK, width=6)
    for j, s in enumerate(lines):
        w, _, x0, _ = text_size(f, s)
        d.text((W / 2 - w / 2 - x0, top + 62 + j * lh), s, font=f, fill=INK)
    pill(d, W / 2, top, chip, font(44), chip_bg, WHITE if chip_bg != YELLOW else INK, (30, 12), 5)
    return im


def day(n):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pill(ImageDraw.Draw(im), W / 2, 300, f"HARI {n}", font(88), YELLOW, INK, (48, 20), 7)
    return im


def bubble():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    box = (150, 250, W - 150, 470)
    d.rounded_rectangle((box[0] + 10, box[1] + 12, box[2] + 10, box[3] + 12), radius=40, fill=(0, 0, 0, 90))
    d.rounded_rectangle(box, radius=40, fill=WHITE, outline=INK, width=6)
    d.polygon([(220, 465), (300, 465), (205, 540)], fill=WHITE, outline=INK)
    d.line([(222, 462), (298, 462)], fill=WHITE, width=8)
    d.text((box[0] + 50, box[1] + 30), "Pihak berkuasa", font=font(40, b"Medium"), fill=GREY)
    d.text((box[0] + 50, box[1] + 90), "Kami akan siasat.", font=font(70), fill=INK)
    return im


def months():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pill(d, W / 2, 300, "3 BULAN KEMUDIAN...", font(70), INK, WHITE, (44, 20), 6)
    pill(d, W / 2, 420, "tiada jawapan", font(48, b"Medium"), (60, 60, 72), WHITE, (30, 12), 5)
    return im


def options(n):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rows = [("1", "Plaster sendiri, duit sendiri", YELLOW), ("2", "Saman", RED), ("3", "Lukis mural", PINK)]
    for j, (num, s, c) in enumerate(rows[:n]):
        y = 250 + j * 140
        box = (100, y, W - 100, y + 110)
        d.rounded_rectangle(box, radius=55, fill=WHITE, outline=INK, width=6)
        d.ellipse((112, y + 12, 198, y + 98), fill=c, outline=INK, width=5)
        w, h, x0, y0 = text_size(font(56), num)
        d.text((155 - w / 2 - x0, y + 55 - h / 2 - y0), num, font=font(56), fill=INK if c == YELLOW else WHITE)
        w, h, x0, y0 = text_size(font(54, b"SemiBold"), s)
        d.text((230 - x0, y + 55 - h / 2 - y0), s, font=font(54, b"SemiBold"), fill=INK)
    return im


def question():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for j, s in enumerate(("KALAU KORANG,", "KORANG BUAT APA?")):
        f = font(100)
        w, h, x0, y0 = text_size(f, s)
        d.text((W / 2 - w / 2 - x0, 230 + j * 120 - y0), s, font=f, fill=YELLOW if j else WHITE,
               stroke_width=12, stroke_fill=INK)
    box = pill(d, W / 2, 545, "KOMEN BAWAH", font(60), RED, WHITE, (40, 16), 6)
    cx, y = W / 2, box[3] + 25
    d.polygon([(cx - 45, y), (cx + 45, y), (cx, y + 60)], fill=RED, outline=INK, width=6)
    return im


CARDS = [
    (12.42, 14.58, day(1)),
    (14.62, 16.3, day(2)),
    (16.34, 19.35, day(3)),
    (46.5, 47.85, bubble()),
    (47.85, 49.4, months()),
    (51.45, 53.32, card(["Ubah suai rumah perlu", "kelulusan majlis tempatan", "(PBT)."], "FAKTA", RED)),
    (53.34, 57.12, card(["Renovate jiran rosakkan", "rumah kita? Boleh tuntut", "ganti rugi."], "FAKTA", RED)),
    (57.16, 59.58, card(["Ambil gambar bertarikh.", "Simpan semua rekod aduan."], "TIP", YELLOW)),
    (60.86, 63.06, options(1)),
    (63.06, 64.0, options(2)),
    (64.0, 65.96, options(3)),
    (65.98, 69.0, question()),
]


def main(src, dst):
    tmp = HERE / "out" / "overlays"
    tmp.mkdir(parents=True, exist_ok=True)
    inputs, chains, last = [], [], "0:v"
    for j, (a, b, im) in enumerate(CARDS):
        path = tmp / f"card{j:02}.png"
        im.save(path)
        dur = b - a
        inputs += ["-loop", "1", "-t", f"{dur:.3f}", "-i", str(path)]
        fade = min(0.15, dur / 4)
        chains.append(
            f"[{j + 1}:v]format=rgba,fade=in:st=0:d={fade}:alpha=1,fade=out:st={dur - fade:.3f}:d={fade}:alpha=1,"
            f"setpts=PTS-STARTPTS+{a}/TB[c{j}]"
        )
        chains.append(f"[{last}][c{j}]overlay=0:0:eof_action=pass[v{j}]")
        last = f"v{j}"
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(src), *inputs, "-filter_complex", ";".join(chains),
           "-map", f"[{last}]", "-map", "0:a", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
           "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(dst)]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--preview":
        sheet = Image.new("RGB", (W * 4 // 3, H * 3 // 3 // 1), (40, 80, 60))
        for j, (_, _, im) in enumerate(CARDS):
            sheet.paste(im.resize((W // 3, H // 3)), ((j % 4) * W // 3, (j // 4) * H // 3), im.resize((W // 3, H // 3)))
        sheet.save(HERE / "out" / "overlays-preview.jpg")
    else:
        main(Path(sys.argv[1]), Path(sys.argv[2]))
