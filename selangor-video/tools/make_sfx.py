#!/usr/bin/env python3
"""LABEL MERAH sound: reads assets/cues.json (written by build.py) -> assets/sfx.wav (48 kHz stereo, all synthesised).
Shapes were measured on the two reference films (research/rujukan-label-merah/STUDY.md §5)."""
import json, os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000
D = json.load(open(os.path.join(ROOT, "assets", "cues.json"))); N = int(D["total"] * SR); out = np.zeros((N, 2)); rng = np.random.default_rng(11)
T = lambda d: np.arange(int(d * SR)) / SR
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
def noise(d, lo, hi): x = band(rng.standard_normal(int(d * SR) + 2000), lo, hi)[2000:]; return x / (np.abs(x).max() + 1e-9)
def sweep(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
def put(x, t, db, pan=0.0):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20); i = int(round(t * SR)); o = max(0, -i); i = max(0, i); j = min(N, i + len(x) - o)
    if j > i: out[i:j, 0] += x[o:o + j - i] * (1 - max(0, pan)); out[i:j, 1] += x[o:o + j - i] * (1 + min(0, pan))

def whoosh():                     # 150 ms up, 90 ms down; peak is at .15
    d = .30; t = T(d); return noise(d, 400, 10000) * np.where(t < .15, (t / .15) ** 2, np.exp(-(t - .15) / .032))
def body(f0, f1, glide, dec, d): t = T(d); return sweep(f1 + (f0 - f1) * np.exp(-t / glide)) * np.exp(-t / dec) * np.minimum(1, t / .002)
def impact(click=.42): t = T(.6); return body(84, 46, .07, .13, .6) + click * noise(.6, 400, 11000) * np.exp(-t / .022)
def stamp():  t = T(.5); return body(120, 50, .035, .10, .5) + .75 * noise(.5, 900, 12000) * np.exp(-t / .016)
def boom():   t = T(2.0); return body(180, 48, .10, .55, 2.0) + .32 * noise(2.0, 120, 7000) * np.exp(-t / .28)
def riser():  d = .62; t = T(d); e = (t / d) ** 2.2; return e * (noise(d, 500, 9000) + .22 * sweep(1000 * 2 ** (t / d)))
def tick():   t = T(.05); return np.sin(2 * np.pi * 1700 * t) * np.exp(-t / .007) + .5 * noise(.05, 3000, 12000) * np.exp(-t / .004)
def paper():  t = T(.16); return noise(.16, 1800, 9000) * np.sin(np.pi * t / .16) ** 2
def marker(): d = .30; t = T(d); return noise(d, 2500, 8000) * np.sin(np.pi * t / d) * (.7 + .3 * np.sin(2 * np.pi * 34 * t))
def slash():  d = .20; t = T(d); return noise(d, 1200, 12000) * (t / d) ** .5 * np.exp(-t / .06)
def count():  # soft accelerating ticks that slow down with the ease-out
    x = np.zeros(int(.75 * SR)); k = tick()
    for u in np.linspace(0, 1, 13): i = int(.7 * (1 - (1 - u) ** .5) * SR); x[i:i + len(k)] += k[:len(x) - i] * (.5 + .5 * u)
    return x

# kind: (sound, seconds from the start of the sound to the moment it must land, peak dBFS)
KIT = dict(whoosh=(whoosh, .15 + .08, -17), impact=(impact, 0, -5), stamp=(stamp, 0, -6), boom=(boom, 0, -3), riser=(riser, .62, -14), tick=(tick, 0, -24),
           paper=(paper, .04, -24), marker=(marker, 0, -26), slash=(slash, .02, -18), count=(count, 0, -25))
pan = 1; n = {}
for c in D["cues"]:
    f, lead, db = KIT[c["kind"]]; pan = -pan; n[c["kind"]] = n.get(c["kind"], 0) + 1
    put(f(), c["t"] - lead, db + 20 * np.log10(c["g"]), pan * .25 if c["kind"] in ("whoosh", "paper", "tick") else 0)
out = np.tanh(out * 1.02); pk = np.abs(out).max(); out *= min(1, .9 / pk)
wavfile.write(os.path.join(ROOT, "assets", "sfx.wav"), SR, (out * 32767).astype(np.int16)); print("sfx", n, "peak %.2f" % np.abs(out).max())
