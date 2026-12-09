#!/usr/bin/env python3
"""Synthesises assets/sfx.wav (numpy only): a low news-style pulse bed, whooshes on scene changes,
ticks on reveals, stamps on DITOLAK / DIBAYAR, a phone ring for the palace call, a glitch on "plot twist",
coin tings, and a soft sting on the closing question.
Event times come from assets/timing.json (the voice), so every sound lands on its word."""
import json, os, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(ROOT, "assets", "timing.json")))
WS, SC, END = T["WS"], T["SCENE"], T["END"]
SR = 48000; N = int(END * SR); out = np.zeros(N); rng = np.random.default_rng(7)
def W(seg, word, n=0):
    c = 0
    for w in WS[seg - 1]:
        if "".join(ch for ch in w["t"].lower() if ch.isalnum() or ch == ".").startswith(word) and c == n: return w["s"]
        if "".join(ch for ch in w["t"].lower() if ch.isalnum() or ch == ".").startswith(word): c += 1
    raise KeyError((seg, word))
def add(t, sig, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i < N: out[i:j] += g * sig[: j - i]
def lp(x, a):  # one-pole low-pass
    y = np.empty_like(x); acc = 0.0
    for k in range(len(x)): acc += a * (x[k] - acc); y[k] = acc
    return y
def env(n, att, rel):
    t = np.arange(n) / SR; return np.minimum(1, t / max(att, 1e-4)) * np.exp(-t / rel)
def whoosh(d=0.55):
    n = int(d * SR); x = lp(rng.standard_normal(n), 0.08); t = np.linspace(0, 1, n)
    return x * np.sin(np.pi * t) ** 2 * 1.6
def tick():
    n = int(0.09 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1850 * t) * 0.5 + np.sin(2 * np.pi * 920 * t)) * env(n, 0.001, 0.018)
def thump(f=55, d=0.5):
    n = int(d * SR); t = np.arange(n) / SR; fr = f * (1 + 2.2 * np.exp(-t / 0.03))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.002, 0.16)
def stamp():
    n = int(0.25 * SR); return thump(70, 0.6) * 1.4 + np.pad(lp(rng.standard_normal(n), 0.35) * env(n, 0.001, 0.04), (0, int(0.35 * SR)))[: int(0.6 * SR)] * 0.9
def swipe():
    n = int(0.22 * SR); t = np.linspace(0, 1, n); x = rng.standard_normal(n) - lp(rng.standard_normal(n), 0.2)
    return x * np.sin(np.pi * t) ** 1.5 * 0.5
# bed: dark pad (A minor) + a soft pulse every beat at 92 bpm
t = np.arange(N) / SR; pad = np.zeros(N)
for f, g in ((55, .5), (110, .35), (130.81, .22), (164.81, .2), (220, .12)):
    pad += g * (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 1.003 * t))
pad *= 0.55 + 0.45 * np.sin(2 * np.pi * t / 8) ** 2
pad *= np.minimum(1, t / 1.0) * np.minimum(1, (END - t) / 1.2)
out += 0.05 * pad
beat = 60 / 92
for k in range(int(END / beat)):
    add(k * beat, thump(48, 0.35), 0.16 if k % 2 == 0 else 0.09)
def ring(d=2.4):
    n = int(d * SR); t = np.arange(n) / SR
    tone = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * t)))
    gate = ((t % 1.2) < 0.75).astype(float)
    return tone * gate * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.1) * 0.35
def ting(f=1800):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t)) * env(n, 0.001, 0.12) * 0.5
def glitch():
    n = int(0.42 * SR); x = rng.standard_normal(n) * 0.6; t = np.arange(n) / SR
    return x * ((t * 26).astype(int) % 2) * np.sign(np.sin(2 * np.pi * 120 * t))
def sweep():
    n = int(1.1 * SR); t = np.arange(n) / SR; f = 220 + 440 * t
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.05, 0.5) * 0.5
# events
for s in SC[1:]: add(s - 0.3, whoosh(), 0.55)
add(0.0, thump(40, 1.2), 0.7)
add(0.15, whoosh(0.4), 0.4)                                      # narrator pops up
add(W(2, "tak") - 0.05, stamp(), 0.9)                             # DITOLAK
add(W(2, "raja") + 0.3, ring(), 0.5)                              # Istana calling
for seg, w, n in ((3, "anthony", 0), (3, "loke", 0), (4, "september", 0), (4, "tahanan", 0), (4, "loke", 0), (5, "rm50", 0),
                  (5, "najib", 1), (5, "keluar", 0), (6, "anwar", 0), (6, "loke", 0), (6, "kementerian", 0), (7, "loke", 0),
                  (7, "banyak", 0), (8, "keputusan", 0), (8, "tapi", 0), (8, "gaji", 0), (8, "sampai", 0), (9, "lepas", 0),
                  (10, "menyesal", 0), (10, "kata", 0), (11, "dua", 0), (11, "satu", 0), (11, "dua", 1), (12, "kalau", 0)):
    add(W(seg, w, n) - 0.12, tick(), 0.5)
add(W(5, "dibayar") - 0.05, stamp(), 0.9)
add(W(6, "plot") - 0.05, glitch(), 0.8); add(W(6, "plot") - 0.05, thump(50, 0.6), 0.6)
add(W(7, "sambung") - 0.05, thump(55, 0.7), 0.8)
add(W(8, "semua") - 0.1, swipe(), 0.6)
for i in range(3): add(W(8, "diderma") + 0.62 + i * 0.22, ting(1700 + 180 * i), 0.6)
add(W(9, "putrajaya") - 0.1, thump(60, 0.5), 0.5); add(W(9, "putrajaya") + 0.1, ting(1300), 0.4)
add(W(10, "tak", 1) - 0.08, thump(50, 0.6), 0.7); add(W(10, "penyesalan") - 0.05, thump(44, 0.9), 0.8)
add(W(12, "komen") - 0.1, thump(46, 1.2), 0.7); add(W(12, "komen") - 0.1, sweep(), 0.35)
out = out / max(1e-9, np.abs(out).max()) * 0.6
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype(np.int16).tobytes())
print("sfx.wav", round(END, 2), "s")
