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
    if t < 12.7: return .95
    if t < 29.4: return .8
    if t < 45: return .88
    if t < 50: return 1.
    if t < 59.9: return .7
    return 1.
b = 0; t = 0.
while t < DUR:
    c = chords[b % 4]; L = lvl(t); drums = t >= 3.0 and not (46.6 < t + bar / 2 < 48.4)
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
def ring(): q = T(.36); return (np.sin(2 * np.pi * 880 * q) + np.sin(2 * np.pi * 1108 * q)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 22 * q))) * np.minimum(1, (.36 - q) / .05) * .5 + np.sin(2 * np.pi * 92 * q) * .35
def siren(d): q = T(d); return np.sin(2 * np.pi * np.cumsum(760 + 260 * np.sin(2 * np.pi * 1.25 * q)) / SR) * np.sin(np.pi * q / d) ** .8
def crowd(d): q = T(d); return flt(noise(d), [300, 1800], "band") * (.6 + .4 * np.sin(2 * np.pi * 1.8 * q)) * np.sin(np.pi * np.clip(q / d, 0, 1)) ** .5
put(x, hit(), 0, .8); put(x, crowd(3.3), 0, .5); put(x, hit(), 2.78, .6)
put(x, hit(), 3.42, 1.4); put(x, siren(2.5), 3.4, .13); put(x, hit(), 4.5, .7)
for i in range(3): put(x, pop(300 + 40 * i), K["tiga"] + .3 + i * .2, .7); put(x, hit(), K["tiga"] + .32 + i * .2, .4)
for i, t in enumerate((8.86, 9.3, K["negatif"] + .04)): put(x, stamp(), t, .8 + .15 * i)
for t in (10.82, 11.5, 12.18): put(x, ring(), t, .5)
put(x, hit(), 12.2, .6)
for i in range(14): put(x, paper(.12), 12.95 + i * .063, .36)
put(x, stamp(), 14.04, 1.); put(x, ping(), 14.06, .2)
for i in range(6): put(x, paper(.1), 14.9 + i * .11, .4); put(x, pop(380 + 30 * i), 15.1 + i * .11, .3)
put(x, stamp(), K["buang"] + .1, 1.15)
for i in range(5): put(x, pop(520 + 70 * i), K["lima"] + .05 + i * .13, .45)
put(x, ping(1175), 17.28, .3); put(x, paper(.4), 18.8, .5)
for t in (K["ponteng"], K["ugut"], 22.74): put(x, stamp(), t + .08, .7)
for i in range(14): put(x, tick(1500 + 90 * (i % 5)), 23.3 + i * .075, .5)
put(x, rise(.7), K["ubah"] - .68, .3); put(x, hit(), K["ubah"] + .04, .9); put(x, ping(784), K["ubah"] + .05, .3)
for i in range(5): put(x, paper(.18), 25.3 + i * .14, .5)
put(x, stamp(), K["nafi"] + .14, 1.05); put(x, paper(.25), 28.36, .5); put(x, stamp(), K["rayuan"] + .06, 1.)
put(x, crowd(3.6), 29.4, .5); put(x, hit(), 31.98, .5); put(x, hit(), 32.52, .8)
for i in range(9): put(x, tick(2300 if i % 2 else 1700), 33.15 + i * .09, .55)
put(x, hit(), 33.98, .8); put(x, hit(), K["polis"] + .05, 1.); put(x, siren(1.6), 34.5, .09); put(x, hit(), 35.3, .6)
for t in (K["anjur"], K["tiada"]): put(x, flt(whoosh(.45, 1500, 5200), 5000), t, .3); put(x, hit(), t + .25, .55)
put(x, stamp(), K["susulan"] + .25, .6)
for t in (45.68, 46.36, 47.04, 47.72): put(x, ring(), t, .5)
put(x, rise(1.1), K["bantuan"] - .98, .55); put(x, hit(), K["bantuan"] + .12, 1.8); put(x, stamp(), K["bantuan"] + .12, 1.)
for i in range(3): put(x, pop(420 + 80 * i), 50.08 + i * .12, .5)
put(x, pop(700), K["betul"], .5); put(x, pop(560), K["lapor"], .5); put(x, stamp(), K["belum"] + .08, .9)
put(x, paper(.4), 56.5, .5); put(x, rise(.7), K["terbukti"] - .58, .35); put(x, stamp(), K["terbukti"] + .12, 1.35)
put(x, stamp(), K["ujian"] + .66, .7); put(x, ping(), K["ujian"] + .66, .2); put(x, stamp(), K["soalan"] + .66, .7); put(x, hit(), K["asas"] + .1, 1.3)
put(x, pop(440), K["a"] + .1, .8); put(x, ping(784), K["a"] + .1, .24); put(x, pop(660), K["b"] + .05, .8); put(x, ping(1046), K["b"] + .05, .24); put(x, hit(), K["end"] + .05, .8); put(x, ping(), K["end"] + .07, .28)
e = np.ones(N); e[-int(.5 * SR):] = np.linspace(1, 0, int(.5 * SR)); save("sfx", np.tanh(x * .9) * e, .85)
