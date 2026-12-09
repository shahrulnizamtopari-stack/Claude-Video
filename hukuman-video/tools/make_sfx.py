#!/usr/bin/env python3
"""Sound bed for hukuman-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
for t in (0.0, T["my"] - 0.5, T["denda"] - 0.1, T["jp"] - 0.35, T["dan"] - 0.2, T["uk"] - 0.35, T["cn"] - 0.35, T["my2"] - 0.35, T["jadi"] - 0.2):
    put(whoosh(1.4), t, 0.38)
for k in ("s44", "y15", "rm50", "y20", "penumpang", "y3", "seumur", "kes", "mati", "seumur2", "y15b", "masih", "nyawa", "setimpal"):
    put(whoosh(.55), T[k] - 0.2, 0.25)
# hook
for i in range(4): put(ping(700 + 120 * i), 0.4 + i * 0.25, 0.4)
put(impact(.8), 2.25, 0.9); put(ping(1300), 2.85, 0.5)
# pins
for k in ("my", "jp", "uk", "cn"): put(ping(990), T[k] + 0.4, 0.35)
# cards
for t in (T["s44"] - 0.3, T["denda"] - 0.15, T["jp"] + 0.4, T["dan"] - 0.1, T["uk"] + 0.4, T["kes"] - 0.1, T["y2009"] - 0.1, T["my2"] + 0.2, T["april"] - 0.1):
    put(pop(), t, 0.8)
put(impact(.4), T["penjara"] + 0.25, 0.5); put(impact(.6), T["y15"], 0.7)
for i in range(12): put(tick(), T["rm50"] - 0.1 + 0.8 * (1 - (1 - i / 12) ** 2), 1)
put(whoosh(.5), T["harga"] - 0.2, 0.3)
for i in range(10): put(tick(), T["y20"] - 0.6 + 0.7 * (1 - (1 - i / 10) ** 2), 1)
put(impact(.5), T["y20"], 0.6)
put(ping(600), T["penumpang"], 0.5); put(impact(.4), T["y3"], 0.6)
put(whoosh(.4), T["sejak"], 0.3); put(impact(.9), T["seumur"], 0.95)
put(impact(.9), T["mati"], 0.95); put(impact(.6), T["rayuan"], 0.6); put(impact(.6), T["seumur2"], 0.6)
for i in range(4): put(pop(), T["my2"] + 0.3 + i * 0.15, 0.6)
put(impact(.7), T["y15b"], 0.8); put(ping(800), T["lesen"], 0.5); put(ping(1200), T["masih"], 0.5)
put(impact(.6), T["nyawa"], 0.7); put(pop(), T["setimpal"] - 0.2, 0.9); put(pop(), T["setimpal"] + 0.1, 0.9)
for i in range(3): put(pop(), T["komen"] + 0.1 + i * 0.35, 0.9)
put(ping(990), T["komen"] + 0.6, 0.6)
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
