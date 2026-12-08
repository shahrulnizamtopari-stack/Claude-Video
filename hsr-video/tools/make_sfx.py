#!/usr/bin/env python3
"""Sound bed for mossad-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
drone[int(T["end_vo"] * SR):] = 0  # dead stop on the final question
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
# HOOK: HSR rush, "Tapi" cut, ECRL arrives, VS
def brake(t, g=0.5):
    n = int(1.0 * SR); tt = np.arange(n) / SR
    sq = (np.sin(2 * np.pi * (3200 - 500 * tt) * tt) * .5 + np.sin(2 * np.pi * (3550 - 600 * tt) * tt) * .3) * (1 + .4 * np.sin(2 * np.pi * 23 * tt))
    put(sq * env(n, .02, .5) * .6 + lp(noise(1.0), 6000)[:n] * env(n, .01, .6) * .3, t, g)
def coins(t, n, g=0.35):
    for k in range(n): put(ping(1568 + 220 * (k % 3)), t + k * 0.09, g)
put(whoosh(1.2), 0.0, 0.6); engine(0.2, 2.2, 0.35); put(pop(), 0.15, 0.7); put(pop(), T["bulan"] + 0.4, 0.8)
for k in range(16): put(tick(), 0.8 + k * 0.08, 0.5)
put(impact(.6), T["n90"] - 0.1, 0.7)
scratch(T["tapi1"] - 0.1, 0.9); boom(T["tapi1"], 0.7); put(whoosh(1.0), T["tapi1"] - 0.3, 0.6)
put(pop(), T["buka"] - 0.1, 0.8); put(whoosh(0.8), T["ecrl1"] - 0.7, 0.6); boom(T["ecrl1"] - 0.1, 0.9)
# 2016
put(whoosh(1.2), T["dua"] - 0.5, 0.6); put(impact(.5), T["dua"] - 0.05, 0.6)
put(pop(), T["duadua1"] - 0.1, 0.8); put(pop(), T["duadua1"] + 0.3, 0.8); boom(T["n2016"] - 0.1, 0.8)
# HSR specs
put(whoosh(1.0), T["hsr1"] - 0.4, 0.5); put(pop(), T["hsr1"] - 0.1, 0.8)
for k in range(14): put(tick(), T["n350"] + k * 0.07, 0.6)
put(pop(), T["n300"], 0.7); put(whoosh(1.4), T["n300"], 0.7); engine(T["n300"], 1.6, 0.35)
for k in range(12): put(tick(), T["n110"] + k * 0.07, 0.6)
put(impact(.5), T["n110"] + 0.8, 0.5)
# ECRL specs
put(whoosh(1.0), T["ecrl2"] - 0.4, 0.5)
for k in range(14): put(tick(), T["n665"] + k * 0.07, 0.6)
put(pop(), T["n160"], 0.7); engine(T["gombak"], 2.2, 0.35); put(ping(1175), T["n4"] + 0.4, 0.5)
for k in range(12): put(tick(), T["n75"] + k * 0.07, 0.6)
# 2018: change, brake
put(whoosh(1.2), T["n2018"] - 0.5, 0.6); boom(T["n2018"] - 0.1, 0.8); put(pop(), T["bertukar"] - 0.6, 0.7)
brake(T["brek"] - 0.2, 0.8); put(impact(.7), T["brek"] - 0.05, 0.8)
put(pop(), T["dirunding"] - 0.1, 0.8); put(ping(1318), T["diteruskan"], 0.5)
put(pop(), T["hsr2"] - 0.1, 0.8); put(tone(196, 1.0, .02, .9) * .5, T["ditangguh"], 0.4)
# 2020 dead
put(whoosh(1.0), T["lepas"] - 0.3, 0.5); boom(T["n2020"] - 0.1, 0.7)
boom(T["mati"] - 0.05, 1.0); glass(T["mati"] + 0.05, 0.6); put(impact(.8), T["mati"], 0.8)
# COMPENSATION
put(whoosh(1.2), T["malaysia"] - 0.4, 0.6); coins(T["bayar"], 10, 0.3)
for k in range(14): put(tick(), T["n102"] + k * 0.07, 0.6)
put(pop(), T["n320"] - 0.2, 0.8); put(whoosh(0.8), T["untuk"] - 0.4, 0.5); put(impact(.6), T["dibina"] - 0.05, 0.8)
# REVIVAL
put(whoosh(1.0), T["sekarang"] - 0.3, 0.6); put(ping(988), T["hidupkan"] + 0.4, 0.5)
put(pop(), T["tapi2"] - 0.2, 0.8); put(lp(noise(.3), 5000) * env(int(.3 * SR), .005, .25) * .5, T["swasta"] - 0.3, 0.5)
for k in range(7): put(pop(), T["tujuh"] + k * 0.1, 0.5)
for k in range(8): put(tick(), T["sampai2"] + k * 0.13, 0.5)
put(impact(.6), T["keputusan"] - 0.1, 0.8)
# CTA
put(whoosh(1.0), T["jadi"] - 0.6, 0.6); put(impact(.5), T["jadi"] - 0.12, 0.6); put(whoosh(0.8), T["atau"] - 0.5, 0.5); put(impact(.5), T["atau"] - 0.3, 0.5)
put(pop(), T["kalau"] - 0.1, 0.9); put(pop(), T["kalau"] + 0.15, 0.9); put(ping(1175), T["korang"], 0.5)
put(whoosh(1.0), T["end_vo"] + 0.1, 0.5); put(pop(), T["end_vo"] + 1.6, 0.8); put(pop(), T["end_vo"] + 2.1, 0.8)
pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
