#!/usr/bin/env python3
"""Effects bed (assets/sfx.wav, 48 kHz mono), synthesised with numpy from the beat times in assets/beats.js."""
import json, os, re, wave
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); src = open(R + "/assets/beats.js").read()
DUR = float(re.search(r"DURATION = ([\d.]+)", src).group(1)); SR = 48000; N = int(SR * DUR); t = np.arange(N) / SR; out = np.zeros(N); rng = np.random.default_rng(7)
T = {k: json.loads(v) for k, v in re.findall(r"(\w+): (\[[^\]]*\])", src.split("export const T")[1].split("};")[0])}
ST = json.loads(re.search(r"STROKE = (\[\[.*?\]\]);", src).group(1)); LAB = [float(x) for x in re.findall(r'\["\w+", "[^"]+", ([\d.]+),', src)]
def filt(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
noise = lambda d: rng.standard_normal(int(d * SR))
bell = lambda n, p=1.5: np.sin(np.pi * np.linspace(0, 1, n)) ** p
def put(s, at, g): i = max(0, int(at * SR)); j = min(N, i + len(s)); out[i:j] += g * s[: j - i]
def tone(a, b, d): return np.sin(2 * np.pi * np.cumsum(np.linspace(a, b, int(d * SR))) / SR)
def thud(f=95): n = int(0.35 * SR); return tone(f * 1.6, f * 0.6, 0.35)[:n] * np.exp(-np.linspace(0, 8, n)) + 0.25 * filt(noise(0.35), 300, 2500) * np.exp(-np.linspace(0, 30, n))
def click(): n = int(0.09 * SR); return filt(noise(0.09), 1200, 8000) * np.exp(-np.linspace(0, 26, n)) + 0.5 * tone(1700, 1500, 0.09)[:n] * np.exp(-np.linspace(0, 22, n))
out += 0.03 * (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.5 * t)) * np.clip(t / 1.5, 0, 1) * np.clip((DUR - 0.3 - t) / 1, 0, 1)
for (a, ha), (b, hb) in zip(ST, ST[1:]):
    d = b - a; n = int(d * SR)
    if hb > ha: put(filt(noise(d), 500, 2600) * bell(n), a, 0.16)                       # suck in
    elif hb < ha:
        put(filt(noise(d), 250, 1400) * bell(n), a, 0.2); k = int(n * 0.5)              # compress
        put(filt(noise(d), 3000, 11000)[k:] * bell(n - k, 0.7), a + d * 0.5, 0.16); put(click(), a + d * 0.55, 0.45); put(thud(), b - 0.05, 0.5)
for k in ["explode", "join", "toLow", "toWide"]: d = T[k][1] - T[k][0] + 0.2; put(filt(noise(d), 300, 3500) * bell(int(d * SR), 2), T[k][0] - 0.1, 0.15)
for k in ["cut", "uncut"]: d = T[k][1] - T[k][0] + 0.3; put((0.4 * tone(500, 1900, d) + filt(noise(d), 2000, 9000)) * bell(int(d * SR)), T[k][0] - 0.15, 0.12)
put(click(), T["join"][1] - 0.15, 0.6); put(thud(70), T["wheelIn"][1] - 0.2, 0.8); put(click(), T["connect"][1] - 0.1, 0.5)
for x in LAB: n = int(0.12 * SR); put(tone(1900, 1900, 0.12) * np.exp(-np.linspace(0, 16, n)), x, 0.1)
n = int(1.6 * SR); k = np.arange(n) / SR; put((np.sin(2 * np.pi * 880 * k) + 0.6 * np.sin(2 * np.pi * 1320 * k)) * np.exp(-np.linspace(0, 5, n)), 15.75, 0.12)
out = np.tanh(out * 2.2) * 0.85
with wave.open(R + "/assets/sfx.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok peak", abs(out).max())
