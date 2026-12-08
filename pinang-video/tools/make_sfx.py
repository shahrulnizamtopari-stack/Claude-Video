#!/usr/bin/env python3
"""Sound bed for pinang-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# hook: fly-in, Kedah fill, coins flowing, RM10 JUTA slam
put(whoosh(1.6), 0.0, 0.4); boom(T["juta1"] - 0.05, 0.8); put(ping(880), T["kedah1"] - 0.3, 0.35); put(ping(1320), T["pulau1"] - 0.2, 0.4)
for i in range(10): put(tone(1900 + 300 * (i % 3), .05, .001, .045) * .35, T["persekutuan1"] + i * 0.42, 1)
put(impact(.5), T["n240"], 0.6); put(whoosh(2.0), T["n240"] + 0.3, 0.45)
# 1786: ship, Francis Light, painting, flag, DISERAHKAN
put(impact(.4), T["y1786"] - 0.2, 0.5); put(lp(noise(3.5), 600) * env(int(3.5 * SR), .8, 1.2) * .5, T["y1786"], 1)
put(whoosh(.9), T["francis"] - 0.5, 0.35); put(impact(.4), T["francis"] - 0.1, 0.45); put(whoosh(.9), T["syarikat"] - 0.4, 0.3); put(impact(.4), T["syarikat"], 0.4)
put(pop(), T["mendarat"] - 0.2, 0.9); put(impact(.5), T["serahkan"], 0.6)
# Siam threat, shield breaks
put(whoosh(2.0), T["harapan"] - 0.4, 0.45); put(ping(660), T["british1"], 0.4); put(lp(noise(1.6), 900) * env(int(1.6 * SR), .3, .6) * .6, T["british1"], 1); boom(T["siam"] - 0.1, 0.6)
put(impact(.6), T["pernah"], 0.8); put(lp(noise(.5), 4000) * env(int(.5 * SR), .002, .4) * .6, T["pernah"] + 0.05, 1)
# 1791 battle, GAGAL
put(whoosh(1.6), T["datang"] + 0.3, 0.4); put(impact(.4), T["y1791"] - 0.2, 0.5); put(lp(noise(2.5), 500) * env(int(2.5 * SR), .4, .8) * .4, T["sultan2"], 1)
k = 0
while T["ambil"] + k * 1.1 < T["lepas"] - 0.3: boom(T["ambil"] + k * 1.1, 0.35); k += 1
boom(T["gagal"] - 0.1, 1.0); put(impact(.7), T["gagal"] - 0.1, 0.8)
# treaty, coin, counter
put(whoosh(1.6), T["lepas"] - 0.2, 0.4); put(whoosh(.9), T["perjanjian"] - 0.5, 0.35); put(impact(.4), T["perjanjian"] + 0.05, 0.45)
put(lp(noise(.9), 3000) * env(int(.9 * SR), .05, .4) * .5, T["british2"], 1); put(ping(1760), T["d6000"] - 0.1, 0.45); put(tone(3200, .35, .001, .3) * .3, T["d6000"], 1)
put(pop(), T["setahun1"], 0.9); put(ping(880), T["seberang"] - 0.2, 0.4); put(lp(noise(1.0), 3000) * env(int(1.0 * SR), .05, .4) * .45, T["y1800"], 1)
for i in range(12): put(tick(), T["naik1"] + 0.6 * (1 - (1 - i / 12) ** 2), 1)
put(impact(.5), T["d10000"], 0.6)
# merdeka: timeline, photo, stamp, 60 years
put(whoosh(2.0), T["malaysia"] - 0.4, 0.45); put(ping(990), T["malaysia"] - 0.3, 0.3); put(ping(1320), T["merdeka"], 0.45); put(impact(.4), T["merdeka"] - 0.1, 0.45)
put(impact(.6), T["berhenti"] - 0.1, 0.7); put(pop(), T["perlembagaan1"] - 0.2, 0.8); put(pop(), T["cuma"] - 0.2, 0.7); put(impact(.4), T["r10000"], 0.5)
for i in range(15): put(tick(), T["selama"] + 1.0 * (1 - (1 - i / 15) ** 2), 1)
# twist: count-up to 10 million
put(whoosh(1.2), T["y2018"] - 0.3, 0.4); put(impact(.4), T["y2018"] - 0.1, 0.5)
for i in range(28): put(tick(), T["naikkan"] + (T["juta10"] + 0.5 - T["naikkan"]) * (i / 28) ** 0.6, 1.2)
boom(T["juta10"] + 0.4, 0.9); put(pop(), T["setahun2"] - 0.1, 0.9); put(impact(.6), T["bukan1"] - 0.1, 0.75)
for k2, key in enumerate(["duit2", "kita", "semua"]): put(pop(), T[key] - 0.1, 0.8)
# Kedah: not enough, bars, news, court
put(whoosh(1.6), T["tapi_kedah"] - 0.2, 0.45); put(impact(.6), T["cukup"] - 0.1, 0.75); put(whoosh(.9), T["menteri"] - 0.5, 0.35); put(impact(.4), T["menteri"] - 0.1, 0.45)
put(pop(), T["y2021"] - 0.2, 0.7); put(ping(990), T["n100"], 0.45); put(lp(noise(.8), 1500) * env(int(.8 * SR), .3, .2) * .6, T["n300"] - 0.3, 1); boom(T["n300"], 1.0)
put(pop(), T["setahun3"] - 0.2, 0.8); put(lp(noise(.7), 3000) * env(int(.7 * SR), .05, .3) * .45, T["dan_kedah"], 1); boom(T["mahkamah1"] - 0.1, 0.7)
# Penang answers
put(whoosh(2.0), T["pg_jawab"] - 0.3, 0.45); put(whoosh(.9), T["pg_jawab"], 0.3); put(impact(.4), T["pg_jawab"] + 0.4, 0.45); put(pop(), T["ikut"] - 0.2, 0.8)
put(pop(), T["negeri"] - 0.3, 0.7); put(impact(.6), T["bukan2"] - 0.1, 0.75); put(lp(noise(.8), 3000) * env(int(.8 * SR), .05, .35) * .45, T["jumpa"] - 0.1, 1); boom(T["mahkamah2"], 0.6)
# ending poll + comments
put(whoosh(1.6), T["jadi"] - 0.2, 0.4); put(pop(), T["dinaikkan"] - 0.3, 0.9); put(pop(), T["dihentikan"] - 0.3, 0.9)
put(pop(), T["orang1"] - 0.2, 0.7); put(pop(), T["penang"] - 0.2, 0.7); put(ping(990), T["komen"] - 0.3, 0.4)
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
