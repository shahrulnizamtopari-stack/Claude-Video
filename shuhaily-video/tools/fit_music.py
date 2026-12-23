#!/usr/bin/env python3
"""Cut a downloaded track to the picture -> assets/music.wav. No re-render needed, run tools/mix.sh after.
Track: arctsound "Suspense Dark" (Pixabay): 120 bpm, a big hit every 8 s at .63 + 8k, last one (48.63) falls into a bare tail,
lone note 3.77 s after it. Every hit is laid on a cut or landing; cuts sit on the half-second grid, stretch stays within 6 %."""
import os, subprocess
import numpy as np
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000; TOTAL = 81.2; X = int(.03 * SR)
H = [.63 + 8 * k for k in range(7)]
# film start, film end, gain dB, source spans (seconds in the track)
MAP = [(0, 4.66, 0, [(H[1] - 4.66, H[1])]),                                # run-up -> DITAHAN KERJA
       (4.66, 12.40, 0, [(H[1], H[2])]),                                   # -> KLIA board
       (12.40, 20.72, -1.5, [(H[2], H[3])]),                                  # -> court
       (20.72, 30.18, -2.5, [(H[3], H[3] + 4), (H[3] + 2, H[4])]),            # -> KETUA PENGARAH slab lands
       (30.18, 39.74, -2.5, [(H[4], H[4] + 4), (H[4] + 2, H[5])]),            # -> suspension letter lands
       (39.74, 45.12, -2.5, [(H[4], H[4] + 2.5), (H[5] - 3, H[5])]),          # -> padlock
       (45.12, 53.00, -2.5, [(H[5], H[6])]),                                  # densest part, climbs to the quote
       (53.00, 60.98, 0, [(H[6], H[6] + 7.98)]),                          # bare tail under his words
       (60.98, 65.84, -2, [(H[1] - 5, H[1])]),                             # empty chair -> BELUM DIBICARAKAN
       (65.84, 73.08, -2, [(H[1], H[1] + 4), (H[1] + 4.5, H[2])]),         # -> 21 JANUARI
       (73.08, 81.20, 0, [(H[6], H[6] + 2), (H[6] + 1, H[6] + 7.12)])]    # tail; lone note lands as the lamp dies (77.9)
src = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, "assets/music-src/arctsound-suspense-dark.mp3"), "-af", "equalizer=f=1100:t=o:w=2.4:g=-4", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").reshape(-1, 2)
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
