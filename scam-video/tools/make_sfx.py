#!/usr/bin/env python3
"""Sound bed for scam-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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

# camera flights
for t in (0.0, T["tau"] - 0.25, T["sg"] - 0.35, T["cn"] - 0.35, T["beberapa"] - 0.25, T["my2"] - 0.35, T["tapi"] - 0.25, T["kepala"] - 0.3, T["jadi"] - 0.3):
    put(whoosh(1.4), t, 0.38)
# money burst: flutter of paper
for i in range(26): put(lp(noise(.08), 3000) * env(int(.08 * SR), .005, .07) * .5, T["hilang"] + i * 0.07, 0.5)
put(impact(.8), T["b3"], 0.9)
for i in range(14): put(tick(), T["b3"] - 0.3 + 0.9 * (1 - (1 - i / 14) ** 2), 1)
put(pop(), T["tau"] - 0.1, 0.8); put(whoosh(.5), T["y100"] - 0.1, 0.3)
put(whoosh(1.0), T["sen23"] - 1.0, 0.5)
for i in range(18): put(lp(noise(.07), 3500) * env(int(.07 * SR), .004, .06) * .5, T["sen23"] - 1.0 + i * 0.05, 0.45)
# coin landing + ring
put(ping(2200), T["sen23"], 0.6); put(ping(2600), T["sen23"] + 0.12, 0.35); put(impact(.4), T["sen23"], 0.4)
put(ping(990), T["sg"] + 0.4, 0.35)
# cane: swish + crack per hit
for h in (T["wajib"], T["rotan"], T["min6"], T["y24"]):
    put(whoosh(.25), h - 0.18, 0.7)
    n = int(.12 * SR); put(noise(.12) * np.exp(-np.arange(n) / SR * 45) * .9, h, 0.9)
put(pop(), T["min6"], 0.6); put(impact(.6), T["y24"], 0.7)
# China
put(ping(990), T["cn"] + 0.5, 0.35); put(ping(700), T["ming"] - 0.2, 0.4); put(pop(), T["y11"] - 0.25, 0.8)
put(impact(1.0), T["dihukum"], 1.0); put(impact(.5), T["dihukum"] + 0.05, 0.5)
put(pop(), T["beberapa"] - 0.05, 0.8)
for i in range(4): put(tick(), T["y4"] + i * 0.12, 1)
put(impact(.6), T["y4"] + 0.4, 0.6)
# Malaysia 420
put(ping(990), T["my2"] + 0.4, 0.35); put(pop(), T["my2"] + 0.2, 0.8); put(impact(.5), T["y10"], 0.6); put(ping(1200), T["disebat"], 0.5)
# mules
put(pop(), T["tapi"] + 0.1, 0.8)
for i in range(16): put(tick(), T["y39"] - 0.1 + 0.8 * (1 - (1 - i / 16) ** 2), 1)
for i in range(11): put(pop(), T["y10k"] - 0.1 + i * 0.09, 0.5)
put(impact(.6), T["y10k"], 0.6)
# syndicate arcs + money
for i in range(3): put(whoosh(.7), T["kepala"] + 0.2 + i * 0.2, 0.3)
for i in range(30): put(lp(noise(.06), 3000) * env(int(.06 * SR), .004, .05) * .35, T["kepala"] + 0.6 + i * 0.09, 0.35)
put(ping(600), T["kepala"], 0.5)
# poll
put(pop(), T["scammer2"] - 0.2, 0.8)
for k in ("ikut", "ikutcn", "kekal"): put(pop(), T[k] - 0.15, 0.9)
put(ping(990), T["komen"], 0.6)
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
