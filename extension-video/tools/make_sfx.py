#!/usr/bin/env python3
"""Sound-effects bed (assets/sfx.wav, 48 kHz mono), all synthesised with numpy. Event times come from assets/beats.js."""
import json, os, re, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "assets", "beats.js")).read()
DUR = float(re.search(r"DURATION = ([\d.]+)", src).group(1))
T = {}
for k, v in re.findall(r"(\w+): (\[[^\]]*\]|[\d.]+),", src.split("export const T")[1].split("};")[0]): T[k] = json.loads(v)
LAB = [float(x) for x in re.findall(r'\["\w+", "[^"]+", ([\d.]+),', src.split("export const LABELS")[1])]
LOADS = [float(x) for x in re.findall(r"\[([\d.]+), \d+, \"", src.split("export const METER")[1].split("};")[0])]
TIPS = [float(x) for x in re.findall(r"\[([\d.]+), \"", src.split("export const TIPS =")[1].split(";")[0])]
SR = 48000; N = int(SR * DUR); out = np.zeros(N); t = np.arange(N) / SR
rng = np.random.default_rng(7)
def filt(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def noise(d): return rng.standard_normal(int(d * SR))
def dec(n, k): return np.exp(-np.linspace(0, k, n))
def env(n, att, rel): e = np.ones(n); a = max(1, int(att * SR)); r = max(1, int(rel * SR)); e[:a] = np.linspace(0, 1, a); e[-r:] *= np.linspace(1, 0, r) ** 2; return e
def tone(f0, f1, d): n = int(d * SR); return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, n)) / SR)
def put(sig, at, g):
    i = int(at * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[i:j] += g * sig[: j - i]
def ramp(a, b): return np.clip((t - a) / (b - a), 0, 1)
def win(a, b, f=0.3): return ramp(a, a + f) * (1 - ramp(b - f, b))
def whoosh(d=0.9): n = int(d * SR); return filt(noise(d), 300, 3500) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2
def zip_(d=1.0): n = int(d * SR); return (0.5 * tone(500, 1900, d) + filt(noise(d), 2000, 9000)) * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5
def tick(f=1900): n = int(0.12 * SR); return np.sin(2 * np.pi * f * np.arange(n) / SR) * dec(n, 16)
def click(): n = int(0.1 * SR); return filt(noise(0.1), 900, 7000) * dec(n, 30) + 0.5 * np.sin(2 * np.pi * 1300 * np.arange(n) / SR) * dec(n, 28)
def thunk(): d = 0.22; n = int(d * SR); return tone(160, 70, d) * dec(n, 9) + 0.6 * filt(noise(d), 600, 5000) * dec(n, 40)
def crackle(d, rate=0.0025): n = int(d * SR); return filt((rng.random(n) < rate) * rng.standard_normal(n) * 4, 1500, 14000) * env(n, 0.05, d * 0.4)
def whoomp(d=0.7): n = int(d * SR); return tone(80, 200, d) * env(n, 0.03, 0.55) + 0.6 * filt(noise(d), 150, 1800) * env(n, 0.02, 0.6)
def pop(f=700): d = 0.12; return tone(f, f * 0.4, d) * env(int(d * SR), 0.002, 0.1)
def beep(f=1250, d=0.13): n = int(d * SR); return np.sign(np.sin(2 * np.pi * f * np.arange(n) / SR)) * 0.4 * env(n, 0.005, 0.03)
def chime(): n = int(1.6 * SR); k = np.arange(n) / SR; return (np.sin(2 * np.pi * 880 * k) + 0.6 * np.sin(2 * np.pi * 1320 * k) + 0.4 * np.sin(2 * np.pi * 1760 * k)) * dec(n, 5)
def rewind(d):  # tape spooling back: falling-then-rising chirps over a fast warble
    n = int(d * SR); k = np.arange(n) / SR; f = 900 + 700 * np.sin(2 * np.pi * 14 * k) * np.linspace(1, 0.4, n)
    return (0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * filt(noise(d), 1500, 7000)) * np.sin(np.pi * np.linspace(0, 1, n)) ** 0.7

back = 1 - ramp(T["rewind"][0], T["rewind"][0] + 0.4)          # fire and heat beds stop when the rewind starts
# beds: studio drone (not in the room), night room with crickets, mains hum with the heat
room = (1 - ramp(T["roomOut"][0], T["roomOut"][1])) + ramp(T["roomIn"][0], T["roomIn"][1]) * back
out += 0.03 * (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.5 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t))) * ramp(0, 1.5) * (1 - 0.7 * room) * (1 - ramp(DUR - 1.2, DUR - 0.2))
cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 28 * t) > 0.3) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 0.9 * t + 1)))
out += 0.012 * cr * (1 - ramp(T["roomOut"][0], T["roomOut"][1])) + 0.02 * filt(rng.standard_normal(N), 100, 600) * room * 0.5
heat = 0.6 * win(T["hookHeat"][0], T["hookHeat"][1] + 0.6, 0.6) + (0.15 * ramp(T["kettle"], T["kettle"] + 0.6) + 0.35 * ramp(T["iron"], T["iron"] + 0.6)) * (1 - ramp(T["toSpec"][0], T["toSpec"][0] + 0.5)) \
    + (0.5 * ramp(T["daisy2"], T["daisy2"] + 0.8) + 0.5 * ramp(T["loads"][2], T["loads"][2] + 1.2)) * back
hum = np.sin(2 * np.pi * 50 * t) + 0.6 * np.sin(2 * np.pi * 100 * t) + 0.35 * np.sign(np.sin(2 * np.pi * 150 * t)) * 0.4
out += 0.06 * hum * np.clip(heat, 0, 1) ** 1.5 * (1 + 0.3 * np.sin(2 * np.pi * 3 * t))
out += 0.05 * filt(rng.standard_normal(N), 2500, 9000) * win(T["flow"][0], T["flow"][1], 0.4) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 9 * t)))   # current buzz
out += 0.05 * filt(rng.standard_normal(N), 3000, 12000) * win(T["specHeat"][0], T["toDaisy"][1], 0.6)                                                # sizzle
fire = ramp(T["fire"] - 0.1, T["fire"] + 0.5) * back
out += 0.16 * filt(rng.standard_normal(N), 90, 1400) * fire * (0.75 + 0.25 * np.sin(2 * np.pi * 7 * t)) * (1 + 1.2 * ramp(T["curtain"][0], T["curtain"][1]))
for a in np.arange(T["fire"], T["rewind"][0], 0.55): put(crackle(0.6, 0.004), a + 0.1 * rng.random(), 0.3)
# one-shots
for k in ["toBars", "toFront", "toSpec", "toDaisy", "roomIn", "toTips", "toEnd"]: put(whoosh(), T[k][0] - 0.1, 0.16)
put(whoosh(1.4), 0.9, 0.14)
for i in range(8): put(thunk(), T["roomOut"][0] + 0.1 + i * 0.13, 0.12); put(thunk(), T["roomIn"][0] + 0.1 + i * 0.18, 0.14)
for k in ["cut", "uncut", "cutSpec", "cutLead", "uncutLead"]: put(zip_(T[k][1] - T[k][0] + 0.3), T[k][0] - 0.15, 0.1)
for k in ["kettle", "iron", "daisy2", "daisy3"]: put(whoosh(0.7), T[k] - 1.0, 0.1); put(thunk(), T[k] + 0.05, 0.5); put(click(), T[k] + 0.08, 0.35)
for k in ["unKettle", "unIron"]: put(click(), T[k] + 0.05, 0.4); put(whoosh(0.6), T[k] + 0.1, 0.1)
for a in T["loads"]: put(pop(600), a, 0.3); put(click(), a + 0.02, 0.25)
for a in LOADS: put(tick(2400), a + 0.1, 0.1)
for a in [T["iron"] + 1.05, T["loads"][2] + 0.4]:
    for i in range(3): put(beep(), a + i * 0.2, 0.22)
for x in LAB: put(tick(), x, 0.1)
for a in TIPS: put(pop(900), a, 0.18)
put(crackle(0.4, 0.004), T["hookHeat"][0] + 1.5, 0.25)
put(crackle(0.7, 0.006), T["spark"] - 0.05, 0.45); put(crackle(0.5, 0.005), T["spark"] + 0.85, 0.35)
put(whoomp(), T["fire"], 0.7); put(whoomp(1.0), T["curtain"][0], 0.6)
put(rewind(T["rewind"][1] - T["rewind"][0] + 0.2), T["rewind"][0] - 0.05, 0.22)
put(chime(), T["toEnd"][1] - 0.2, 0.1)
out = np.tanh(out * 1.2) * 0.8
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print("sfx", DUR, "s, peak", round(float(np.abs(out).max()), 3), "loads", LOADS, "tips", TIPS)
