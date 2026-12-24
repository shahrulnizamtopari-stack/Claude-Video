#!/usr/bin/env python3
"""Cut a downloaded track to the picture -> assets/music.wav. No re-render needed, run tools/mix.sh after.
Track: tatamusic "Motivational" (Pixabay): 90 bpm, 4/4 (bar 2.667 s), first downbeat 2.67, breaks before 26.68 and 93.34,
fullest part from 48.02, last hit 114.68. The breaks sit under the praise, under "Tapi yang lebih menarik" and before the last question."""
import os, subprocess
import numpy as np
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000; TOTAL = 57.6; X = int(.03 * SR)
# film start, film end, gain dB, source spans (seconds in the track)
MAP = [(0, 6.92, 0, [(19.76, 26.68)]),            # praise, then the break -> Asyraf lands
       (6.92, 20.04, -1, [(26.68, 40.02)]),       # five bars -> "berbeza"
       (20.04, 35.55, -2.5, [(48.02, 63.35)]),    # fullest part: letters, law book, chairs
       (35.55, 39.70, 1, [(22.68, 26.68)]),       # break: "Tapi yang lebih menarik" -> UMNO lands across the House
       (39.70, 47.04, -1, [(93.34, 100.67)]),     # talks -> 9 January (11 beats)
       (47.04, 52.45, -2.5, [(66.69, 72.02)]),    # two bars -> the question
       (52.45, 54.04, 2, [(91.75, 93.34)]),       # break
       (54.04, 57.60, 1, [(114.68, 118.24)])]     # last hit rings out
src = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, "assets/music-src/tatamusic-motivational.mp3"), "-af", "equalizer=f=1100:t=o:w=2.4:g=-4", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").reshape(-1, 2)
def cut(a, b):
    """Source a..b plus X samples of lead-in, so neighbours can cross-fade."""
    i, j = int(a * SR) - X, int(b * SR); return src[i:j].astype("f8")
def join(parts):
    out = parts[0]
    for p in parts[1:]: r = np.linspace(0, 1, X)[:, None]; out = np.vstack([out[:-X], out[-X:] * np.sqrt(1 - r) + p[:X] * np.sqrt(r), p[X:]])
    return out
def stretch(x, n):
    r = len(x) / n
    if abs(r - 1) < .002: y = x
    else:
        y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", f"rubberband=tempo={r}:transients=crisp:pitchq=quality", "-f", "f32le", "-"], input=x.astype("f4").tobytes(), capture_output=True, check=True).stdout, "f4").reshape(-1, 2).astype("f8")
    return np.vstack([y, np.zeros((max(0, n - len(y)), 2))])[:n], r
N = int(TOTAL * SR); out = np.zeros((N + X, 2))
for a, b, g, spans in MAP:
    y, r = stretch(join([cut(*s) for s in spans]), int(b * SR) - int(a * SR) + X); assert .94 < r < 1.06, (a, r)
    f = np.ones(len(y)); f[:X] = np.sqrt(np.linspace(0, 1, X)); f[-X:] = np.sqrt(np.linspace(1, 0, X)); i = int(a * SR)          # buffer is shifted by X
    out[i:i + len(y)] += y * f[:, None] * 10 ** (g / 20); print(f"{a:6.2f}-{b:6.2f}  speed x{r:.3f}")
out = out[X:][:N]; t = np.arange(N) / SR
out *= (np.minimum(1, t / .08) * np.minimum(1, (TOTAL - t) / 1.2))[:, None]
out *= .7 / np.abs(out).max(); wavfile.write(os.path.join(ROOT, "assets/music.wav"), SR, (out * 32767).astype("i2")); print("music fitted", TOTAL)
