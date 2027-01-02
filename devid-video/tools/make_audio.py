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
    if t < 4.1: return .5
    if t < 17.4: return .8
    if t < 24.2: return .9
    if t < 29.1: return .7
    if t < 43.5: return .88
    return 1.
def drums_on(t, bar): return t >= 4.0 and not (24.2 < t + bar / 2 < 29.2) and not (43.4 < t + bar / 2 < 45.9)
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
put(x, hit(), 0, .8)
for i in range(13): put(x, tick(2300 if i % 2 else 1700), .2 + i * .24, .55)
put(x, ping(784), 2.86, .2)
put(x, creak(), 4.05, .8); put(x, hit(), 4.9, .6); put(x, rise(.7), 4.15, .25)
for i in range(5): put(x, pop(300 + 30 * i), 5.05 + i * .07, .35)
put(x, stamp(), K["kunci"], 1.2); put(x, clank(), K["kunci"] + .01, .8); put(x, clank(), K["mulut"] - .02, .9); put(x, stamp(), K["sidang"] + .08, .8)
put(x, paper(.4), 8.1, .5)
for k in ("johari", "khaled", "asyraf"): put(x, stamp(), K[k] + .12, .85)
for i in range(3): put(x, clank(), 14.12 + i * .28, .22); put(x, hit(), 14.12 + i * .28, .45)
put(x, pop(), K["menara"], .5)
for i in range(6): put(x, ping(660 + 88 * i), 17.62 + i * .2, .12)
put(x, pop(), 19.5, .5); put(x, pop(660), 19.84, .5); put(x, paper(.35), 20.2, .45)
for t in (21.86, 22.34, 22.76, 23.4): put(x, pop(620), t, .5)
for i in range(6): put(x, buzz() if i % 2 == 0 else pop(500 + 40 * i), K["tular"] + i * .17, .4)
put(x, creak(.6), 24.35, .5)
for w in range(3):
    for i in range(8): put(x, step(), 24.72 + w * .95 + i * .4, .42 + .03 * i)
    put(x, pop(700 - 60 * w), 25.07 + w * .95, .55)
put(x, whoosh(.4), 29.12, .8); put(x, stamp(), 29.5, .7); put(x, hit(), 29.5, .6); put(x, buzz(), 30.0, .25)
put(x, paper(.4), 30.5, .5); put(x, stamp(), 35.1, 1.1)
for t in (9.55, 20.6, K["tidak"] - .08, 42.0, 42.2): put(x, flt(whoosh(.45, 1500, 5200), 5000), t, .22)
for k in range(2):
    for i in range(3): put(x, pop(420 + 60 * i), 37.6 + k * .45 + i * .1, .35)
for i in range(9): put(x, paper(.12), 38.68 + i * .075, .42)
put(x, stamp(), K["jan9"] + .14, 1.); put(x, ping(), K["jan9"] + .16, .25); put(x, paper(.35), 41.76, .5); put(x, stamp(), K["ditangguh"] + .12, 1.)
put(x, rise(1.0), 44.85, .4); put(x, creak(.8), 45.4, .7); put(x, hit(), K["bilik"] + .1, 1.1); put(x, stamp(), K["bilik"] + .1, .6)
put(x, stamp(), K["a"], .8); put(x, ping(784), K["a"], .2); put(x, rise(.5), 47.86, .35); put(x, hit(), K["pecah"], 1.7); put(x, cracks(), K["pecah"], 1.2)
put(x, stamp(), K["b"] + .04, .8); put(x, ping(1046), K["b"] + .04, .2); put(x, crowd(2.3), 50.4, .45)
for i in range(22): put(x, paper(.09), 50.98 + .028 * i, .22)
put(x, pop(560), K["end"] + .05, .8); put(x, ping(), K["end"] + .07, .25)
e = np.ones(N); e[-int(.5 * SR):] = np.linspace(1, 0, int(.5 * SR)); save("sfx", np.tanh(x * .9) * e, .85)
