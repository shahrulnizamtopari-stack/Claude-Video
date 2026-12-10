#!/usr/bin/env python3
"""Sound bed for rasuah-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# hook: globe fly-in, slam, states light up, money rain
put(whoosh(1.8), 0.0, 0.45); boom(T["rasuah"] + 0.05, 0.8)
for i, k in enumerate([0, 0.35, 0.7, 1.05]): put(ping(880 + 110 * i), T["perlis1"] + k, 0.3)
put(ping(1320), T["sabah1"], 0.35)
for i in range(10): put(lp(noise(.18), 3500) * env(int(.18 * SR), .005, .15) * 0.5, T["berjuta"] - 0.2 + i * 0.09, 1)
put(impact(.5), T["berjuta"], 0.5)
# SPRM count
put(pop(), T["tahun24"] - 0.2, 0.8)
for i in range(16): put(tick(), T["n1334"] - 0.3 + 1.4 * (1 - (1 - i / 16) ** 2), 1)
put(impact(.5), T["n1334"] + 1.1, 0.5)
for i in range(3): put(pop(), T["n1334"] + 0.4 + i * 0.15, 0.5)
# Perlis
put(whoosh(1.8), T["mula"] - 0.2, 0.5); put(ping(990), T["perlis2"] - 0.2, 0.4); put(pop(), T["tuntutan"] - 0.3, 0.8)
for i in range(10): put(tick(), T["palsu"] - 0.2 + 1.0 * (1 - (1 - i / 10) ** 2), 1)
boom(T["palsu"], 0.5)
n = int(1.6 * SR); tt = np.arange(n) / SR; put(lp(noise(1.6), 900) * np.sin(np.pi * tt / 1.6) * 0.45, T["percutian"] - 0.3, 1)
boom(T["januari"] - 0.35, 0.7); put(pop(), T["januari"] - 0.1, 0.7)
# Penang
put(whoosh(1.4), T["pinang"] - 0.3, 0.45); put(ping(1100), T["terowong"], 0.4)
n = int(1.2 * SR); put(lp(noise(1.2), 400) * env(n, .2, .6) * 0.5, T["terowong"], 1)
put(pop(), T["ketua"] - 0.3, 0.8)
for i in range(10): put(tick(), T["suapan"] - 0.2 + 1.0 * (1 - (1 - i / 10) ** 2), 1)
put(pop(), T["lima"] - 0.2, 0.8); put(pop(), T["saksi"] - 0.6, 0.8)
for i in range(14): put(tick(), T["saksi"] - 0.7 + 1.0 * (1 - (1 - i / 14) ** 2), 1)
boom(T["mengaku"] - 0.1, 0.7)
# Melaka
put(whoosh(1.4), T["melaka"] - 0.3, 0.45); put(ping(990), T["melaka"], 0.35); put(pop(), T["setiausaha"] - 0.3, 0.8)
boom(T["ditahan1"] - 0.1, 0.8); for_ticks = [put(tick(), T["disyaki"] + 0.9 * (1 - (1 - i / 9) ** 2), 1) for i in range(9)]
n = int(1.4 * SR); put(lp(noise(1.4), 300) * env(n, .3, .7) * 0.6, T["tambak"] - 0.3, 1)
# Johor
put(whoosh(1.2), T["johor"] - 0.3, 0.4); put(pop(), T["johor"] - 0.1, 0.8)
for i in range(20): put(tick(), T["tujuh"] - 0.2 + i * 0.05, 0.8)
for i in range(12): put(tone(330, .05, .002, .04) * .3, T["separuh"] - 0.3 + i * 0.05, 1)
put(impact(.5), T["separuh"] + 0.4, 0.5)
# Sabah water
put(whoosh(2.2), T["tapi1"], 0.55); boom(T["gempak"], 0.8); put(ping(1320), T["sabah2"] + 0.2, 0.4)
put(pop(), T["y2016"] - 0.2, 0.8)
for i in range(16): put(lp(noise(.07), 2500) * env(int(.07 * SR), .002, .06) * 0.7, T["rampas"] - 0.2 + i * 0.07, 1)
boom(T["rampas"], 1.0)
for i in range(12): put(tick(), T["rampas"] + 1.2 * (1 - (1 - i / 12) ** 2), 1)
put(pop(), T["mei"] - 0.2, 0.8); boom(T["disabitkan"], 0.7)
n = int(.35 * SR); put(lp(noise(.35), 4000) * env(n, .01, .3) * 0.6, T["serentak"] - 0.2, 1); put(impact(.6), T["serentak"], 0.7)
put(pop(), T["lapan2"] + 0.3, 0.7)
# mining
put(whoosh(1.0), T["skandal"] - 0.2, 0.35)
for i in range(4): put(impact(.25), T["lesen"] - 0.1 + i * 0.32, 0.35)
put(pop(), T["dua"] - 0.3, 0.8)
for i in range(6): put(pop(), T["dua"] + 0.2 + i * 0.15, 0.4)
boom(T["kenapa"] - 0.1, 0.9)
# ending: suggestion bubbles
put(whoosh(1.6), T["jadi"] - 0.2, 0.4); put(ping(990), T["jadi"] + 0.1, 0.35)
for i in range(3): put(pop(), T["cadangan"] + i * 0.55, 1.0)
put(ping(1320), T["komen"], 0.45)
put(whoosh(1.0), T["end_vo"] + 0.3, 0.35); put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)



pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
