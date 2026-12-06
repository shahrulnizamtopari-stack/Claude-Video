#!/usr/bin/env python3
"""Sound bed for kereta-china-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
drone[int(T["jadi"] * SR):] = 0  # dead stop on the final question
put(drone * 0.035, 0, 1)

def boom(t, g=0.9):
    n = int(1.2 * SR); tt = np.arange(n) / SR
    put(np.sin(2 * np.pi * (110 * np.exp(-tt * 3) + 38) * tt) * np.exp(-tt * 2.4), t, g); put(impact(.8), t, g * 0.8)
def glass(t, g=0.8):
    for k in range(9): put(tone(2200 + 900 * rng.random(), .35, .001, .3) * .5, t + 0.012 * k, g)
    put(lp(noise(.4), 6000) * env(int(.4 * SR), .001, .35) * .6, t, g)
def scratch(t, g=0.6):
    n = int(.35 * SR); tt = np.arange(n) / SR; put(np.sign(np.sin(2 * np.pi * (300 + 900 * np.sin(tt * 18)) * tt)) * env(n, .005, .2) * .25 + lp(noise(.35), 2500) * .3, t, g)
def zap(t, g=0.6):
    n = int(.4 * SR); tt = np.arange(n) / SR; put(np.sin(2 * np.pi * (1800 * np.exp(-tt * 9) + 200) * tt) * env(n, .002, .3) * .5, t, g)
def engine(t, d, g=0.5):
    n = int(d * SR); tt = np.arange(n) / SR; s = lp(noise(d), 600) * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * tt)) + np.sin(2 * np.pi * (60 + 90 * tt / d) * tt) * .4
    put(s * env(n, .2, d * .5), t, g)
def drip(t, g=0.5):
    n = int(.25 * SR); tt = np.arange(n) / SR; put(np.sin(2 * np.pi * (900 + 1400 * tt / .25) * tt) * env(n, .002, .2) * .5, t, g)
# HOOK: photo, map, closure
put(whoosh(1.4), 0.0, 0.4); put(pop(), 0.15, 0.4)
put(whoosh(1.2), T["malaysia1"] - 0.25, 0.6); put(pop(), T["malaysia1"] - 0.1, 0.7); put(pop(), T["malaysia1"] + 0.6, 0.7)
boom(T["tutup"] - 0.08, 1.0); put(impact(.6), T["tutup"], 0.9); glass(T["tutup"], 0.4); zap(T["tutup"] + 0.1, 0.4)
put(pop(), T["tujuh"] - 0.15, 0.8)
for i in range(7): put(tick(), T["tujuh"] + 0.1 + i * 0.12, 1)
# artery
put(whoosh(1.8), T["ramai"] + 0.1, 0.8); put(pop(), T["ramai"] + 1.0, 0.6)
for i in range(4): put(tone(70, .18, .005, .15) * .9, T["urat"] - 0.1 + i * 0.8, 0.9); put(tone(65, .14, .005, .12) * .7, T["urat"] + 0.2 + i * 0.8, 0.8)
boom(T["urat"] - 0.1, 0.6)
# count
put(whoosh(1.4), T["tahun"] - 0.45, 0.8)
for i in range(20): put(tick(), T["n102"] - 0.2 + 1.3 * (1 - (1 - i / 20) ** 2), 1)
put(impact(.5), T["n102"] + 1.1, 0.8); put(ping(1320), T["n102"] + 1.15, 0.4)
put(pop(), T["n300"] - 0.15, 0.8); put(whoosh(0.8), T["n300"] + 0.05, 0.4)
# oil
put(whoosh(1.5), T["hampir2"] - 0.45, 0.8)
for i in range(12): put(tick(), T["pertiga"] - 0.2 + 0.8 * (1 - (1 - i / 12) ** 2), 1)
put(ping(990), T["pertiga"] + 0.6, 0.4); put(whoosh(0.8), T["laut"] - 0.2, 0.4)
put(impact(.5), T["separuh"] - 0.05, 0.8)
for i in range(12): put(tick(), T["separuh"] - 0.1 + 0.8 * (1 - (1 - i / 12) ** 2), 1)
# reroute
put(whoosh(1.6), T["kalau2"] - 0.45, 0.8); put(impact(.6), T["kalau2"] + 0.2, 0.9)
engine(T["pusing"] - 0.2, 2.6, 0.4); put(pop(), T["pusing"] - 0.1, 0.6)
put(ping(880), T["sunda"], 0.5); put(ping(1100), T["lombok"], 0.5)
boom(T["milik"] - 0.1, 0.7); put(pop(), T["milik"] - 0.1, 0.7)
# costs
put(whoosh(1.0), T["tambang"] - 0.3, 0.6)
for k in ["tambang", "insurans", "harga"]:
    n_ = int(0.6 * SR); tt_ = np.arange(n_) / SR; put(np.sin(2 * np.pi * (300 + 700 * tt_ / 0.6) * tt_) * env(n_, .01, .2) * .35, T[k], 0.6)
put(impact(.5), T["mendadak"] - 0.05, 0.8)
for i in range(4): put(pop(), T["barang"] - 0.1 + i * 0.2, 0.7)
for i in range(4): put(ping(1000 + 150 * i), T["naik2"] + i * 0.12, 0.35)
# why not
put(whoosh(1.4), T["tapi"] - 0.4, 0.7); scratch(T["tapi"] - 0.05, 0.5)
boom(T["senjata"] - 0.6, 0.7); glass(T["senjata"] - 0.5, 0.3); zap(T["senjata"], 0.4)
# law
put(whoosh(1.0), T["undang"] - 0.3, 0.6); put(pop(), T["undang"] - 0.1, 0.5)
put(pop(), T["transit"] - 0.15, 0.7); put(ping(990), T["transit"] + 1.2, 0.4)
put(impact(.6), T["digantung"] - 0.05, 1.0); glass(T["digantung"], 0.6)
# warship, ports
put(whoosh(1.6), T["perang"] - 0.45, 0.9); boom(T["perang"] - 0.35, 0.9); engine(T["perang"] - 0.3, 2.4, 0.5)
put(whoosh(1.2), T["pelabuhan"] - 0.2, 0.6); put(pop(), T["klang"] - 0.1, 0.7); put(pop(), T["klang"] + 0.7, 0.7)
boom(T["rugi"] - 0.1, 0.8); put(impact(.5), T["rugi"], 0.7)
for i in range(8): put(pop(), T["rugi"] + 0.2 + i * 0.15, 0.25)
# CTA
put(whoosh(1.0), T["jadi"] - 0.15, 0.6); put(ping(1100), T["rahsia"], 0.4)
put(whoosh(1.0), T["atau2"] - 0.45, 0.7); boom(T["atau2"] - 0.05, 0.6)
put(pop(), T["cuba"] - 0.1, 0.9); put(pop(), T["cuba"] + 0.15, 0.9)
put(ping(990), T["cuba"] + 0.3, 0.5); put(whoosh(1.0), T["end_vo"] + 0.3, 0.4); put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
