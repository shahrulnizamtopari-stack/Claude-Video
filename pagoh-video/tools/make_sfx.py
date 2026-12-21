#!/usr/bin/env python3
"""Sound bed for pagoh-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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

# low drone under everything
n = N; tt = np.arange(n) / SR
drone = sum(np.sin(2 * np.pi * f * tt + k) / k for k, f in enumerate([55, 110, 165, 220], 1))
drone *= (0.6 + 0.4 * np.sin(2 * np.pi * tt / 9)) * env(n, 2.0, 2.5)
put(drone * 0.035, 0, 1)

# camera flights (as K in index.html)
for t in (0.0, T["sembilan"] - 0.3, T["bedah"] - 0.1, T["polis"], T["kl"] - 0.3, T["tapi"], T["kelima"], T["seorang2"]):
    put(whoosh(1.3), t, 0.35)
# zoom punches (as ZP)
for k in ("diikat1", "dipukul1", "n80", "dipukul2", "kecederaan", "n48", "rohingya", "unhcr", "positif", "sepuluh1", "bebas", "jawab", "direman", "pendakwa", "keadilan"):
    put(whoosh(.55), T[k] - 0.2, 0.28)
# impacts on the bad-news words
for k, gn in (("n76", .9), ("mati", .7), ("bernyawa", .6), ("kejam1", .95), ("darah", .6), ("sepuluh2", .95), ("kejam2", .6)):
    put(impact(.7), T[k], gn)
# pins
for k in ("pagoh", "suami", "kl"): put(ping(660), T[k] + 0.05, 0.45)
put(ping(990), T["kelima"] + 0.6, 0.35)
# victims card pops
for k, d in (("suami", -0.2), ("pembantu", -0.1), ("dipukul2", -0.3)): put(pop(), T[k] + d, 0.8)
# cards in
for t in (T["suami"] - 0.3, T["bedah"] - 0.1, T["kurang"] - 0.2, T["suspek1"] - 0.2, T["empat"] - 0.15, T["keempat"] - 0.2, T["tapi"] - 0.05, T["kelima"] - 0.1):
    put(pop(), t, 0.7)
# 48 h count + trail ticks
for i in range(10): put(tick(), T["kurang"] + 0.9 * (1 - (1 - i / 10) ** 2), 1)
# suspects pop
for i in range(4): put(pop() * .7, T["empat"] + i * 0.08, 0.6)
put(pop() * .7, T["wanita"] - 0.2, 0.6); put(ping(880), T["sepasang"] - 0.1, 0.35); put(ping(1200), T["unhcr"], 0.3)
# 10 records count
for i in range(10): put(tick(), T["sepuluh1"] - 0.2 + 0.9 * (1 - (1 - i / 10) ** 2), 1.2)
put(ping(520), T["positif"], 0.4)
# status rows + stamp
for k, d in (("direman", -0.2), ("dirujuk", -0.2), ("pendakwa", 0.4)): put(pop(), T[k] + d, 0.8)
put(impact(.8), T["pendakwa"] + 0.2, 0.8)
# final line
put(impact(.5), T["layak"] - 0.1, 0.5)
# outro clicks
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
