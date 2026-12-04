#!/usr/bin/env python3
"""Sound bed for air-johor-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# hook: water drop, coin, price slam
put(whoosh(1.2), T["tiga"] - 0.4, 0.35); put(ping(1500), T["tiga"] + 0.6, 0.4); put(tone(1800, .08, .002, .07) * .4 + tone(2400, .08, .002, .07) * .3, T["tiga"] + 1.3, 1)
put(pop(), T["lima"] - 0.6, 0.8); boom(T["lima"], 0.7)
for i in range(10): put(tick(), T["y64"] - 0.3 + 0.6 * (1 - (1 - i / 10) ** 2), 1)
# 1962: two drops and a scroll
put(impact(.5), T["ikut"] + 0.2, 0.5); put(impact(.5), T["ikut"] + 0.7, 0.5); put(pop(), T["y62"] - 0.2, 0.8)
# water flow + pipe
n = int(3.0 * SR); tt = np.arange(n) / SR; put(lp(noise(3.0), 900) * env(n, .5, 1.0) * 0.5, T["n250"] - 0.6, 1)
for i in range(12): put(tick(), T["n250"] + 0.9 * (1 - (1 - i / 12) ** 2), 1)
put(whoosh(1.0), T["harganya"] - 0.4, 0.35); put(ping(1320), T["tiga2"], 0.4); put(whoosh(1.0), T["beli2"] - 0.4, 0.35); put(ping(990), T["lima2"], 0.5)
# plot twist
boom(T["plot"], 1.0); put(whoosh(1.4), T["sg4"], 0.35); put(pop(), T["sg4"] - 0.1, 0.8)
put(whoosh(1.4), T["n300"] - 0.6, 0.4); for_ = [put(tick(), T["n300"] + 0.9 * (1 - (1 - i / 12) ** 2), 1) for i in range(12)]
put(ping(1100), T["linggiu"], 0.5)
# why no rise
put(whoosh(1.2), T["kenapa"] - 0.3, 0.35); boom(T["kenapa"], 0.6); put(pop(), T["terlepas"] - 1.4, 0.8); put(pop(), T["masih"] - 1.1, 0.8); put(impact(.5), T["masih"] - 0.6, 0.6)
put(pop(), T["menurut"] + 0.6, 0.7); put(pop(), T["n60"], 0.7); put(pop(), T["rm625"], 0.7); put(impact(.7), T["semua"], 0.8)
# dependence
put(whoosh(1.0), T["pelik"] - 0.6, 0.35); put(impact(.8), T["bergantung"], 0.8)
# ending
put(ping(880), T["tamat"], 0.4); put(ping(1320), T["y2061"], 0.5); put(impact(.5), T["jadi4"], 0.5); put(impact(.5), T["jadi4"] + 0.5, 0.5)
put(pop(), T["berat"] - 0.4, 0.9); put(pop(), T["untung"] - 0.4, 0.9); put(ping(990), T["komen"], 0.5)
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
