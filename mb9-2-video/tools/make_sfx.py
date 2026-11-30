#!/usr/bin/env python3
"""Sound bed for mb9-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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

# camera flights (as K)
for t in (0.0, T["kali"] - 0.3, T["jumaat"] - 0.2, T["kenapa"] - 0.2, T["tuanku"] - 0.2, T["langkah"] - 0.2):
    put(whoosh(1.4), t, 0.35)
for k in ("sembilan1", "kekal", "majoriti", "n22", "jadi", "berlaku", "six", "empat", "gugur", "n10", "lebih", "kekal2", "y2027", "selesai"):
    put(whoosh(.55), T[k] - 0.2, 0.3)
put(impact(.8), T["kekal"], 0.95); put(pop(), T["ismail1"] - 0.2, 0.7)
put(pop(), T["kali"] - 0.1, 0.8)
for i in range(6): put(pop() * .6, T["majlis"] - 0.1 + i * 0.08, 0.5)
put(impact(.7), T["jadi"] - 0.05, 0.85); put(pop(), T["ada2"] - 0.1, 0.8); put(impact(.7), T["berlaku"] - 0.05, 0.85)
put(ping(660), T["istana2"], 0.5)
for i in range(4): put(pop(), T["empat"] - 0.1 + i * 0.1, 0.7)
for i in range(2): put(pop(), T["dua_pn"] - 0.1 + i * 0.12, 0.7)
put(pop(), T["ismail3"] - 0.2, 0.7); put(pop(), T["setiap"] - 0.1, 0.7); put(impact(.4), T["setiap"] + 0.9, 0.5)
put(pop(), T["dan_mereka"] - 0.1, 0.8); put(impact(.6), T["gugur"], 0.7)
put(pop(), T["n10"] - 0.2, 0.7); put(impact(.6), T["dibatalkan"], 0.7)
for i in range(14): put(tick(), T["lebih"] - 0.2 + 1.2 * (1 - (1 - i / 14) ** 2), 1)
put(ping(660), T["tuanku"], 0.45); put(pop(), T["tuanku"] - 0.1, 0.8)
for k in ("n27", "sidang"): put(ping(990), T[k], 0.4)
put(pop(), T["pada"], 0.8); put(pop(), T["pada"] + 0.2, 0.8); put(ping(880), T["komen"] - 0.1, 0.4)
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
