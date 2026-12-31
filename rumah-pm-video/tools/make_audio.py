#!/usr/bin/env python3
"""Music (assets/music.wav) and sound effects (assets/sfx.wav), 48 kHz stereo-from-mono, made from scratch (no samples).
Times come from assets/story.js. Vectorised, a few seconds to run."""
import os, re, wave
import numpy as np
from scipy.signal import butter, sosfilt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); js = open(R + "/assets/story.js").read()
arr = lambda n: [float(x) for x in re.search(n + r": \[([\d., ]+)\]", js).group(1).split(",")]
S, W = arr("S"), arr("WIPES"); K = {k: float(v) for k, v in re.findall(r"(\w+): ([\d.]+)", re.search(r"K: \{(.*?)\}", js).group(1))}
DUR = float(re.search(r"DUR: ([\d.]+)", js).group(1)); SR = 48000; N = int(SR * DUR); rng = np.random.default_rng(4)
def flt(x, f, kind="low", o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
T = lambda d: np.arange(int(d * SR)) / SR
def put(b, s, t, g=1.):
    i = int(t * SR)
    if i < 0: s = s[-i:]; i = 0
    if i >= N: return
    j = min(N, i + len(s)); b[i:j] += g * s[:j - i]
def noise(d): return rng.standard_normal(int(d * SR))
def save(n, x, pk):
    x = x / np.abs(x).max() * pk
    with wave.open(f"{R}/assets/{n}.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# ---- music: tense news pulse, C minor, 108 BPM
B = 60 / 108; bar = 4 * B; m = np.zeros(N); pad = np.zeros(N); chords = [(36, 60, 63, 67), (32, 60, 63, 68), (41, 60, 65, 68), (31, 59, 62, 67)]
kick = lambda: np.sin(2 * np.pi * (48 * T(.3) + 11 * (1 - np.exp(-T(.3) * 26)))) * np.exp(-T(.3) * 13)
hat = lambda: flt(noise(.05), 7000, "high") * np.exp(-T(.05) * 90)
clap = lambda: flt(noise(.18), [900, 4500], "band") * np.exp(-T(.18) * 26)
def saw(f, d, n=12): t = T(d); return sum(np.sin(2 * np.pi * f * k * t + k) / k for k in range(1, n) if f * k < 9000)
def lvl(t):
    if t < 3.3: return .6
    if t < 13: return .85
    if t < 25: return .8
    if t < 36: return .9
    if t < 43: return .75
    if t < 54.5: return .95
    return 1.
def drums_on(t, bar): return t >= 1.0 and not (45.7 < t + bar / 2 < 47.7) and not (28.2 < t + bar / 2 < 30.5)
b = 0; t = 0.
while t < DUR:
    c = chords[b % 4]; L = lvl(t); drums = drums_on(t, bar)
    for i in range(8): put(m, flt(saw(hz(c[0] + 12 * (i % 4 == 3)), .24), 420) * np.exp(-T(.24) * 9), t + i * B / 2, .34 * L)
    for n in c[1:]:
        s = flt(saw(hz(n) * (1 + .002 * (n % 3)), bar + .3, 8), 900 + 500 * L); e = np.minimum(1, T(bar + .3) / .5) * np.minimum(1, (bar + .3 - T(bar + .3)) / .35); put(pad, s[:len(e)] * e, t, .055 * L)
    for i in range(16):
        n = c[1 + (i * 2) % 3] + 12 * (1 + (i % 5 == 4)); q = T(.16); put(m, np.sin(2 * np.pi * hz(n) * q) * np.exp(-q * 24), t + i * B / 4, .085 * L)
    if drums:
        for i in (0, 1.5, 2) + ((3.5,) if b % 2 else ()): put(m, kick(), t + i * B, .75 * L)
        for i in (1, 3): put(m, clap(), t + i * B, .16 * L)
        for i in range(8): put(m, hat(), t + (i + .5) * B / 2, .07 * L)
    b += 1; t = b * bar
m += pad; e = np.ones(N); e[-int(1.0 * SR):] = np.linspace(1, 0, int(1.0 * SR)) ** 1.5; save("music", np.tanh(m * 1.2) * e, .8)
# ---- effects
x = np.zeros(N)
def whoosh(d=.5, lo=500, hi=4200): q = np.linspace(0, 1, int(d * SR)); return (flt(noise(d), [lo, hi], "band") * np.sin(np.pi * q ** .7) ** 2) * 1.5
def hit(g=1.): q = T(.8); return (np.sin(2 * np.pi * (44 * q + 9 * (1 - np.exp(-q * 14)))) * np.exp(-q * 5.5) + flt(noise(.8), 1400) * np.exp(-q * 22) * .9) * g
def stamp(): q = T(.35); return hit()[:len(q)] * .9 + flt(noise(.35), [1200, 6000], "band") * np.exp(-q * 60) * .8
def pop(f=520): q = T(.12); return np.sin(2 * np.pi * (f * q + 9 * np.exp(-q * 40))) * np.exp(-q * 34)
def tick(f=2300): q = T(.03); return np.sin(2 * np.pi * f * q) * np.exp(-q * 170)
def paper(d=.3): q = T(d); return flt(noise(d), 2500, "high") * np.exp(-q * 9) * (.5 + .5 * np.sign(np.sin(q * 190)) * rng.random(len(q)))
def ping(f=988): q = T(.7); return (np.sin(2 * np.pi * f * q) + .4 * np.sin(2 * np.pi * f * 2.01 * q)) * np.exp(-q * 7)
def rise(d): q = np.linspace(0, 1, int(d * SR)); return (flt(noise(d), 5000) * q ** 2.5 * .7 + np.sin(2 * np.pi * np.cumsum(180 + 900 * q ** 2) / SR) * q ** 2 * .35)
for t in W: put(x, whoosh(.45), t - .22, .8)
for t in S[1:]:
    if t not in W: put(x, whoosh(.32, 900, 6000), t - .1, .38)
def creak(d=.9): q = T(d); f = 95 + 60 * np.sin(q * 5) + 25 * np.sin(q * 31); return flt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.4 + .6 * np.sin(q * 44) ** 2), [300, 2600], "band") * np.sin(np.pi * q / d) ** .7 * .5
def clank(): q = T(.5); return sum(np.sin(2 * np.pi * f * q) * np.exp(-q * d) for f, d in ((523, 13), (1310, 18), (2217, 24), (3480, 34))) * .45 + flt(noise(.5), 3000, "high") * np.exp(-q * 80) * .8
def step(): q = T(.16); return np.sin(2 * np.pi * 88 * q) * np.exp(-q * 42) + flt(noise(.16), 900) * np.exp(-q * 55) * .7
def cracks(): q = T(.7); g = (rng.random(len(q)) > .9975) * rng.standard_normal(len(q)) * 6; return flt(g, [500, 7000], "band") * np.exp(-q * 4) * 2 + flt(noise(.7), 2200) * np.exp(-q * 15) * 1.2
def buzz(): q = T(.34); return np.sign(np.sin(2 * np.pi * 172 * q)) * np.sin(np.pi * q / .34) ** .3 * (np.sin(2 * np.pi * 24 * q) > -.4) * .22
def crowd(d): q = np.linspace(0, 1, int(d * SR)); return flt(noise(d), [300, 1700], "band") * np.sin(np.pi * q) ** 1.2 * (1 + .3 * np.sin(q * 60)) * .8
def shutter(): q = T(.12); return flt(noise(.12), 2500, "high") * (np.exp(-q * 120) + .8 * np.exp(-np.abs(q - .055) * 260))
def rewind(d): q = T(d); return np.sin(2 * np.pi * np.cumsum(500 + 900 * q / d + 260 * np.sign(np.sin(q * 95))) / SR) * np.sin(np.pi * q / d) ** .5 * .35 + flt(noise(d), [900, 5000], "band") * .3
put(x, hit(), 0, .9); put(x, stamp(), .3, .9)
for i in range(14): put(x, tick(2300 if i % 2 else 1700), .6 + 1.2 * (i / 14) ** .8, .5)
put(x, stamp(), K["minggu"] + .04, .8); put(x, buzz(), 3.45, .45); put(x, buzz(), 3.62, .3); put(x, ping(784), 4.86, .2)
put(x, whoosh(.3), 5.95, .5); put(x, hit(), K["keluar"] + .06, 1.1)
put(x, stamp(), K["dis10"] + .06, 1.); put(x, whoosh(.35), K["eisen"] - .15, .6); put(x, stamp(), K["eisen"] + .1, .7); put(x, pop(), 10.42, .5); put(x, ping(988), K["sumpah"], .22); put(x, stamp(), K["netan"] + .1, .7); put(x, stamp(), K["ganti"] + .05, 1.1)
put(x, rise(1.5), 13.1, .5); put(x, whoosh(1.4, 300, 3000), 13.2, .7); put(x, hit(), 14.62, 1.3); put(x, pop(), 15.02, .5)
for i in range(7): put(x, clank(), K["scaf"] + i * .11, .28 + .04 * (i % 3))
put(x, stamp(), K["sejak"] + .08, 1.); put(x, pop(), 19.1, .45); put(x, pop(620), K["apt"] + .08, .6); put(x, ping(784), K["apt"] + .1, .18); put(x, hit(), K["sini"], 1.1); put(x, pop(420), K["sini"] + .02, .5)
for i in range(4): put(x, shutter(), 25.3 + [0, .16, .42, .6][i], .5)
put(x, stamp(), K["setuju"] + .1, 1.); put(x, stamp(), K["jan10"], 1.); put(x, ping(), K["jan10"] + .02, .22); put(x, pop(), 27.74, .5)
for i in range(5): put(x, shutter(), 28.45 + [0, .2, .5, .66, 1.1][i], .4)
put(x, rise(.8), 29.65, .3); put(x, stamp(), K["tunggu"] - .04, 1.2)
put(x, whoosh(.9, 300, 3000), 31.0, .6); put(x, pop(), 32.0, .6); put(x, whoosh(1.0, 300, 3000), 33.1, .7)
for i in range(26): put(x, tick(1500 + 40 * i), 33.92 + i * .041, .3)
put(x, hit(), K["jauh"], .9)
put(x, stamp(), K["nafi"] + .1, 1.4); put(x, paper(.4), 39.4, .5); put(x, flt(whoosh(.5, 1500, 5200), 5000), K["arahan"] - .1, .25); put(x, pop(), K["agensi"], .55)
put(x, rise(1.0), 44.3, .55); put(x, whoosh(.8), 44.5, .6); put(x, hit(), K["iran"], 1.5)
for i in range(3): put(x, ping(660), 45.32 + i * .24, .2)
put(x, rewind(1.55), 46.1, .75); put(x, hit(), 47.7, 1.4); put(x, stamp(), 47.7, .6)
put(x, stamp(), K["bennett"] + .1, .8); put(x, whoosh(.3), K["konvoi"] + .1, .6)
for t in (51.98, 52.72, 53.4): put(x, shutter(), t, .8); put(x, hit(), t, .45)
for i in range(27): put(x, tick(2000), 51.4 + 1.95 * i / 27, .3)
put(x, stamp(), 53.36, .9); put(x, ping(784), 53.38, .2)
for i in range(10): put(x, paper(.12), 54.9 + i * .1, .5)
put(x, stamp(), K["jan10b"] + .08, 1.1); put(x, ping(), K["jan10b"] + .1, .25)
put(x, whoosh(.35), K["a"] - .45, .5); put(x, stamp(), K["a"] + .1, .9); put(x, whoosh(.35), K["b"] - 1.4, .5); put(x, stamp(), K["b"] - 1.05, .7); put(x, hit(), K["b"], 1.1)
put(x, pop(560), K["end"] + .1, .8); put(x, ping(), K["end"] + .12, .25)
e = np.ones(N); e[-int(.5 * SR):] = np.linspace(1, 0, int(.5 * SR)); save("sfx", np.tanh(x * .9) * e, .85)
