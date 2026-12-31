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
    if t < 3.2: return .55
    if t < 17.7: return .8
    if t < 27.8: return .9
    if t < 44.5: return .85
    return 1.
b = 0; t = 0.
while t < DUR:
    c = chords[b % 4]; L = lvl(t); drums = t >= 3.0 and not (44.4 < t + bar / 2 < 45.72)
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
put(x, hit(), 0, .8); put(x, stamp(), K["d31"] + .05, .9)
for i in range(12): put(x, tick(2300 if i % 2 else 1700), 3.5 + i * .2, .5)
for i in range(9): put(x, paper(.14), K["tunggu"] - .4 + i * .115, .42)
put(x, stamp(), K["jan9"] + .45, .85); put(x, ping(), K["jan9"] + .47, .22)
for t in (12.1, 13.1, 18.5, 23.0, 23.4, K["quo"] - .05): put(x, flt(whoosh(.4, 1500, 5200), 5000), t, .22)
put(x, stamp(), K["ditangguh"] + .12, 1.)
for i in range(46): put(x, tick(1500 + i * 22), 15.15 + i * .027, .26)
put(x, ping(1175), 16.45, .25); put(x, paper(.4), 11.5, .5); put(x, paper(.4), 17.8, .5)
for k in ("tpm", "kpt"): put(x, stamp(), K[k] + .2, .95)
put(x, hit(), K["d31b"] + .1, .6); put(x, pop(), 33.95, .5); put(x, pop(680), K["sumpah"], .6); put(x, ping(), K["sumpah"] + .05, .2)
for i in range(3): put(x, pop(420 + 60 * i), K["tiada"] + i * .12, .4)
put(x, rise(.8), K["terbatal"] - .72, .3); put(x, stamp(), K["terbatal"] + .1, 1.1); put(x, paper(.55), K["terbatal"] + .5, .85)
put(x, rise(1.0), K["tembung"] - .97, .5); put(x, hit(), K["tembung"] + .04, 1.7); put(x, stamp(), K["tembung"] + .04, .9)
put(x, pop(440), K["a"], .8); put(x, ping(784), K["a"], .22); put(x, pop(660), K["b"], .8); put(x, ping(1046), K["b"], .22); put(x, pop(560), K["end"] + .05, .8); put(x, ping(), K["end"] + .07, .25)
e = np.ones(N); e[-int(.5 * SR):] = np.linspace(1, 0, int(.5 * SR)); save("sfx", np.tanh(x * .9) * e, .85)
