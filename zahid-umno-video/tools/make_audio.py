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
def lvl(t): return .6 if t < 3.6 else .85 if t < 8.7 else .55 if t < 13.9 else 1. if t < 21.8 else .7 if t < 25.6 else .85 if t < 34.5 else .95
def drums_on(t, bar): return t >= 1.7 and not (8.7 < t + bar / 2 < 13.9) and not (28.0 < t + bar / 2 < 29.9)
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
def snap(): q = T(.3); return flt(noise(.3), [900, 8000], "band") * np.exp(-q * 45) * 1.6 + np.sin(2 * np.pi * (180 * q + 14 * np.exp(-q * 30))) * np.exp(-q * 16)
put(x, hit(), 0, .8); put(x, hit(), K["hilang"], 1.2); put(x, buzz(), K["hilang"] + .02, .3); put(x, stamp(), K["umno"] + .08, 1.); put(x, ping(784), K["umno"] + .1, .2)
for i in range(9): put(x, paper(.1), 3.86 + i * .07, .4); put(x, tick(), 3.86 + i * .07, .5)
put(x, stamp(), S[1] + .8, 1.)
for i in range(16): put(x, pop(380 + 16 * i), K["sebulat"] + .02 + .02 * i, .28)
put(x, hit(), K["sebulat"] + .1, .8); put(x, crowd(1.1), K["sebulat"], .4); put(x, stamp(), K["tarik"] + .5, 1.2)
for i in range(6): put(x, tick(1700 if i % 2 else 2300), 8.95 + i * .27, .5)
put(x, pop(), K["malam"], .4); put(x, clank(), K["beza"], .5); put(x, hit(), K["beza"], 1.3); put(x, buzz(), K["beza"] + .04, .4)
put(x, ping(660), K["awani"] - .1, .25); put(x, pop(700), K["awani"] - .12, .5)
put(x, rise(.9), K["gagal"] - .92, .4); put(x, hit(), K["gagal"], 1.7); put(x, cracks(), K["gagal"], 1.3); put(x, stamp(), K["sepakat"], 1.)
for i in range(8): put(x, paper(.12), 15.98 + i * .045, .4)
put(x, stamp(), K["kabinet"], .9); put(x, stamp(), K["kabinet"] + .12, .9)
put(x, crowd(2.3), 18.0, .4)
for i in range(22): put(x, paper(.09), K["wakil"] - .5 + .028 * i, .22)
for i in range(9): put(x, paper(.12), S[9] + .05 + i * .055, .42)
put(x, stamp(), K["jan9"] + .18, 1.1); put(x, ping(), K["jan9"] + .2, .25)
for d in (.3, .75): put(x, hit(), 21.9 + d, .5)
put(x, stamp(), K["ubah"], 1.)
for i in range(10): put(x, pop(420 + 40 * i), K["tempoh"] + i * .1, .35)
put(x, pop(), 25.85, .5); put(x, clank(), K["hilangj"] + .33, 1.); put(x, clank(), K["hilangj"] + .5, .5); put(x, whoosh(.4), K["tpm"] - .1, .6); put(x, stamp(), K["tpm"] + .22, 1.2)
put(x, creak(.9), 28.1, .35); put(x, buzz(), 29.0, .25); put(x, hit(), K["lemah"] + .1, .8)
put(x, paper(.4), 29.95, .5); put(x, paper(.35), 34.6, .5); put(x, paper(.35), 32.32, .5); put(x, stamp(), 33.2, 1.1)
for t in (K["jelas"] + .3, K["fasal"] - .12, 33.4): put(x, flt(whoosh(.45, 1500, 5200), 5000), t, .22)
for t, f in ((S[15] + .62, 784), (S[16] + .18, 1046)): put(x, stamp(), t, .9); put(x, ping(f), t, .2)
for i in range(26): put(x, paper(.12), 34.75 + i * .105, .22)
put(x, creak(1.2), 37.55, .6); put(x, creak(1.1), 39.95, .7)
for i, k in enumerate(("makin", "hilangc")): put(x, snap(), K[k] + .1, 1.2); put(x, hit(), K[k] + .1, .8 + .4 * i)
put(x, hit(), K["cengkam"] + .1, 1.4); put(x, clank(), K["cengkam"] + .1, .5)
put(x, pop(560), K["end"] + .05, .8); put(x, ping(), K["end"] + .07, .25)
e = np.ones(N); e[-int(.5 * SR):] = np.linspace(1, 0, int(.5 * SR)); save("sfx", np.tanh(x * .9) * e, .85)
