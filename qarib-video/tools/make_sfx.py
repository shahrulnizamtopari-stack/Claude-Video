#!/usr/bin/env python3
"""Quiet sound bed for LENTERA (no music): room tone, lantern crackle, paper card drops/lifts, ink stamps,
warm swells when the light rises. Times from assets/beats.js. Writes assets/sfx.wav (48 kHz mono)."""
import json, os, re, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "assets", "beats.js")).read()
DUR = float(re.search(r"DURATION = ([\d.]+)", src).group(1))
WARM = json.loads(re.search(r"WARMTH = (\[.*?\]\]);", src).group(1))
CARDS = {k: dict(re.findall(r"(\w+): ([\d.]+)", v)) for k, v in re.findall(r"(\w+): \{([^}]*)\}", src.split("CARDS")[1])}
SR = 48000; N = int(SR * DUR); out = np.zeros(N); t = np.arange(N) / SR
rng = np.random.default_rng(11)
def filt(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def noise(d): return rng.standard_normal(int(d * SR))
def env(n, att, rel): e = np.ones(n); a = max(1, int(att * SR)); r = max(1, int(rel * SR)); e[:a] = np.linspace(0, 1, a); e[-r:] *= np.linspace(1, 0, r) ** 2; return e
def put(sig, at, g):
    i = int(at * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[i:j] += g * sig[: j - i]
def warmth(x): return np.interp(x, [k[0] for k in WARM], [k[1] for k in WARM])
# room tone: dark noise, very low
out += 0.010 * filt(noise(DUR)[:N], 60, 900)
# lantern crackle grows with warmth
cr = filt((rng.random(N) < 0.0018) * rng.standard_normal(N) * 3, 1800, 12000)
out += 0.05 * cr * (0.15 + 0.85 * warmth(t))
def paper_drop(d=0.42): n = int(d * SR); return filt(noise(d), 700, 6000) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * (1 + 0.5 * np.sin(2 * np.pi * 23 * np.arange(n) / SR))
def paper_lift(d=0.6): return paper_drop(d)[::-1]
def stamp():
    d = 0.32; n = int(d * SR); k = np.arange(n) / SR
    body = np.sin(2 * np.pi * (95 - 40 * k / d) * k) * np.exp(-k * 22)
    return 0.9 * body + 0.35 * filt(noise(d), 300, 3000) * np.exp(-k * 45)
def swell(d=2.6, root=110.0):
    n = int(d * SR); k = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * root * m * k + p) for a, m, p in [(1, 1, 0), (.55, 1.5, 1), (.4, 2, 2), (.18, 3, .5)])
    return s * np.sin(np.pi * np.clip(k / d, 0, 1)) ** 1.6 * (1 + 0.1 * np.sin(2 * np.pi * 4.5 * k))
for k, c in CARDS.items():
    put(paper_drop(), float(c["in"]) - 0.05, 0.10)
    put(paper_lift(), float(c["out"]), 0.07)
    if "stamp" in c: put(stamp(), float(c["stamp"]) - 0.01, 0.30)
    if "ghost" in c: put(paper_drop(0.8) * 0.5, float(c["ghost"]), 0.06)
put(paper_drop(0.5), 18.8, 0.10)                 # KATA KUNCI card slides in
put(swell(3.2, 110), 16.3, 0.07)                  # fa inni qarib: the light comes on
put(swell(2.2, 146.8), 25.2, 0.04)               # zoom punch "sekarang"
put(swell(3.0, 110), 39.8, 0.05)                 # light back up, no doa lost
put(swell(4.0, 98), 41.8, 0.045)                 # end card
for b in (35.45, 36.55, 38.25):                  # tasbih beads: soft wooden click
    n = int(0.08 * SR); kk = np.arange(n) / SR; put(np.sin(2 * np.pi * 1450 * kk) * np.exp(-kk * 60) + 0.3 * filt(noise(0.08), 2000, 8000) * np.exp(-kk * 80), b, 0.10)
out = np.tanh(out * 1.2) / 1.2
w = wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); w.close(); print("sfx", DUR, "s,", len(CARDS), "cards")
