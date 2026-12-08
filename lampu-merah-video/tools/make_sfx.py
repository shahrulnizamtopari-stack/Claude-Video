#!/usr/bin/env python3
"""Sound bed for lampu-merah-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
assets/story.js (VO time), so run tools/build_story.py first."""
import os, re, json, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = open(os.path.join(ROOT, "assets", "story.js")).read()
T = json.loads(re.search(r"export const T = (\{.*?\});", js).group(1))
DUR = float(re.search(r"DURATION = ([\d.]+)", js).group(1))
SR = 48000; N = int(SR * DUR); out = np.zeros(N); rng = np.random.default_rng(3)

def lp(x, fc):
    a = 1 - np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def env(n, att, rel):
    e = np.ones(n); a = int(att * SR); r = int(rel * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r) ** 2
    return e
def put(sig, t, g):
    i = int(t * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[i:j] += g * sig[: j - i]
def tone(f, d, att=.003, rel=None):
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * f * tt) * env(n, att, rel if rel is not None else d * .8)
def noise(d): return rng.standard_normal(int(d * SR))
def whoosh(d=1.2):
    s = noise(d); n = len(s); tt = np.linspace(0, 1, n)
    s = lp(s, 1800) * np.sin(np.pi * tt) ** 2
    return s * 0.9
def impact(d=.6):
    s = lp(noise(d), 900) * env(int(d * SR), .002, d * .9)
    n2 = int(d * SR); tt2 = np.arange(n2) / SR
    sub = np.sin(2 * np.pi * (70 * np.exp(-tt2 * 4) + 42) * tt2) * env(n2, .002, d * .85)
    return s * 1.1 + sub
def ping(f=880):
    a = tone(f, .5, .002, .45); b = tone(f * 2.01, .3, .002, .28); a[:len(b)] += .4 * b
    return a * 0.4
def pop():
    d = .09; n2 = int(d * SR); tt2 = np.arange(n2) / SR
    return np.sin(2 * np.pi * (520 * np.exp(-tt2 * 30) + 180) * tt2) * env(n2, .001, .08) * .6
def tick(): return tone(2400, .025, .001, .02) * .25

# low sea drone under everything (soft, with harmonics so phones play it)
n = N; tt = np.arange(n) / SR
drone = sum(np.sin(2 * np.pi * f * tt + k) / k for k, f in enumerate([55, 110, 165, 220], 1))
drone *= (0.6 + 0.4 * np.sin(2 * np.pi * tt / 9)) * env(n, 2.0, 2.5)
put(drone * 0.035, 0, 1)

def boom(t, g=0.9):
    n = int(1.2 * SR); tt = np.arange(n) / SR
    put(np.sin(2 * np.pi * (110 * np.exp(-tt * 3) + 38) * tt) * np.exp(-tt * 2.4), t, g); put(impact(.8), t, g * 0.8)
def beep(t, f=1000, d=.12, g=.35): put(tone(f, d, .003, .03), t, g)
def screech(t, d=.5, g=.5):
    n = int(d * SR); tt = np.arange(n) / SR
    s = noise(d); s = s - lp(s, 1800); s = lp(s, 4200) * np.sin(2 * np.pi * 2600 * tt) * 0 + s
    s *= (0.4 + 0.6 * np.sin(np.pi * tt / d)) * env(n, .04, .1); put(s * 0.5 + tone(2300, d, .05, .1) * .25, t, g)
def crash(t, g=0.6):
    put(impact(.5), t, g)
    for k in range(6): put(lp(noise(.06), 5000) * env(int(.06 * SR), .001, .05), t + 0.04 + k * 0.05 * rng.random(), g * 0.5)
def thunk(t, g=0.9): put(impact(.45), t, g); put(tone(60, .4, .002, .35), t, g * 0.6)

T_ = T
# hook: light goes yellow, then red
beep(0.4, 880); beep(T_["merah"] - 0.05, 660, .18, .45); put(impact(.5), T_["merah"], 0.6)
put(impact(.4), T_["nyawa"], 0.4); boom(T_["melayang"], 0.8)
put(whoosh(2.2), T_["sabtu"] - 0.2, 0.45)
put(ping(990), T_["empat"], 0.5); put(pop(), T_["simpang"], 0.8); put(whoosh(1.0), T_["hospital"] - 0.4, 0.25)
# dashcam + Lexus card
put(pop(), T_["sebuah"] - 0.05, 0.9); put(pop(), T_["lexus"], 0.7)
# junction: red light alarm, Lexus runs it, impact
put(whoosh(0.8), T_["dipercayai"] - 0.6, 0.3); put(pop(), T_["dipercayai"] - 0.5, 0.7)
for i in range(3): beep(T_["langgar"] - 0.2 + i * 0.25, 1180, .1, .3)
put(whoosh(1.1), T_["langgar"], 0.4)
IMP = T_["merempuh"] + 0.2
screech(IMP - 0.45, .45, 0.45); boom(IMP, 1.0); crash(IMP + 0.02, 0.8); crash(IMP + 0.6, 0.45); crash(IMP + 0.75, 0.35); crash(IMP + 0.85, 0.3)
put(pop(), T_["muhammad"] - 0.15, 0.7); put(tone(220, 1.6, .2, 1.2) * .5 + tone(330, 1.6, .2, 1.2) * .3, T_["meninggal"], 0.5)
# six vehicles
for i in range(6): put(pop(), T_["enam"] + i * 0.14, 0.7)
put(impact(.4), T_["dua"], 0.4)
# who is the driver
put(whoosh(1.2), T_["siapa"] - 0.3, 0.35); put(pop(), T_["siapa"] - 0.1, 0.8); put(impact(.4), T_["siapa"] + 0.2, 0.4)
for k in ("pemandu", "ditanggung", "dua2", "visa"): put(pop(), T_[k], 0.6)
# charge
put(whoosh(1.2), T_["isnin"] - 0.3, 0.35); put(pop(), T_["isnin"] - 0.1, 0.8); thunk(T_["didakwa"], 1.0)
put(pop(), T_["memandu"] - 0.3, 0.7)
# penalty
put(whoosh(1.4), T_["kalau"] - 0.2, 0.35); put(pop(), T_["kalau"] - 0.1, 0.7)
for i in range(10): put(tick(), T_["penjara"] + 0.3 + (T_["sepuluh"] - T_["penjara"]) * (1 - (1 - i / 10) ** 2), 1)
boom(T_["sepuluh"], 0.6); put(pop(), T_["denda"], 0.7); put(pop(), T_["hilang"], 0.7)
# plea + bail
put(whoosh(1.2), T_["mengaku"] - 0.4, 0.3); thunk(T_["mengaku"], 0.8)
for k in ("diikat", "pasport", "lesen2", "kes"): put(pop(), T_[k], 0.6)
# family
put(whoosh(1.4), T_["keluarga"] - 0.3, 0.25); put(tone(196, 2.0, .3, 1.5) * .4 + tone(294, 2.0, .3, 1.5) * .25, T_["keadilan"], 0.6)
# question
beep(T_["pada"], 880); beep(T_["hukuman"], 660, .18, .4)
for i in range(4): put(pop(), T_["hukuman"] + 0.4 + i * 0.35, 0.7)
put(ping(990), T_["komen"], 0.5)
put(whoosh(1.0), T_["end_vo"] + 0.3, 0.3); put(pop(), T_["end_vo"] + 1.6, 1); put(pop(), T_["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
