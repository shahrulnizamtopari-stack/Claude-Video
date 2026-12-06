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
drone[int(T["siapa2"] * SR):] = 0  # dead stop on the final question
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
# HOOK: train, board, slam
put(whoosh(1.4), 0.0, 0.5); engine(0.1, 2.2, 0.35); put(pop(), T["n12"] - 0.25, 0.8)
put(impact(.4), T["tapi1"] - 0.1, 0.7); scratch(T["tapi1"] - 0.15, 0.4)
for i in range(5): put(impact(.25), T["tapi1"] + i * 0.3 + 0.3, 0.45); put(pop(), T["tapi1"] + i * 0.3 + 0.32, 0.4)
for i in range(5): put(tick(), T["tapi1"] + 1.0 + i * 0.18, 1)
boom(T["drama"] - 0.1, 0.9); glass(T["drama"], 0.35)
# 2016: China arc
put(whoosh(1.6), T["siapa"] - 0.45, 0.9); put(pop(), T["siapa"] - 0.1, 0.6)
put(whoosh(1.0), T["y2016"] - 0.2, 0.5); put(ping(990), T["y2016"], 0.35)
put(pop(), T["cccc"] - 0.2, 0.7); put(whoosh(0.8), T["harga"] - 0.2, 0.4)
put(impact(.5), T["n55"] - 0.05, 0.8); put(ping(1320), T["n55"], 0.4)
for i in range(14): put(tick(), T["n85"] - 0.1 + 0.8 * (1 - (1 - i / 14) ** 2), 1)
put(impact(.4), T["n85"] + 0.7, 0.5)
for i in range(6): put(pop(), T["n85"] + 0.2 + i * 0.3, 0.25)
# 2018: govt change, RM81, suspended
put(whoosh(1.6), T["y2018"] - 0.45, 0.9); engine(T["y2018"], 1.4, 0.25)
put(whoosh(0.9), T["bertukar1"] - 0.3, 0.6); put(impact(.4), T["bertukar1"] + 0.3, 0.6)
put(pop(), T["lim"] - 0.2, 0.6)
for i in range(16): put(tick(), T["n81"] - 0.9 + 0.9 * (1 - (1 - i / 16) ** 2), 1)
boom(T["n81"] - 0.05, 0.85)
put(impact(.6), T["gantung"] - 0.05, 1.0); scratch(T["gantung"], 0.5)
# 2019: renegotiate, south
put(whoosh(1.0), T["mahathir"] - 0.2, 0.6); put(pop(), T["n44"] - 0.1, 0.7)
n_ = int(0.9 * SR); tt_ = np.arange(n_) / SR; put(np.sin(2 * np.pi * (900 * np.exp(-tt_ * 1.8) + 140) * tt_) * env(n_, .01, .5) * .4, T["n44"] - 0.3, 0.5)
put(whoosh(1.2), T["selatan"] - 0.2, 0.6); put(pop(), T["selatan"] - 0.1, 0.6)
# 2020-21: north, Genting, Selangor
put(whoosh(1.0), T["tapi2"] - 0.2, 0.6); put(whoosh(0.9), T["bertukar2"] - 0.3, 0.6); put(impact(.4), T["bertukar2"] + 0.3, 0.6)
put(whoosh(1.4), T["utara"] - 0.2, 0.7); put(pop(), T["utara"] - 0.1, 0.6); engine(T["utara"] + 0.3, 1.6, 0.35)
put(impact(.5), T["n50"] - 0.05, 0.7); put(ping(1180), T["n50"], 0.35)
zap(T["selangor"] - 0.1, 0.6); put(pop(), T["selangor"] - 0.1, 0.7); drip(T["tadahan"], 0.6); drip(T["tadahan"] + 0.4, 0.4)
# 1MDB
boom(T["bab"] - 0.1, 0.9); glass(T["bab"] - 0.05, 0.3)
put(whoosh(1.0), T["mahkamah"] - 0.2, 0.6); put(pop(), T["mahkamah"], 0.5)
put(impact(.6), T["dakwa"] - 0.05, 0.9)
put(ping(700), T["mdb"] - 0.2, 0.4); put(impact(.4), T["mdb"], 0.6)
put(pop(), T["najib3"] - 0.15, 0.7); put(impact(.6), T["dibuktikan"] - 0.1, 0.9)
# today: flip, coaster, train, bars
put(whoosh(1.4), T["hari"] - 0.3, 0.8); put(impact(.4), T["hari"] + 0.2, 0.5)
put(impact(.5), T["n75"] - 0.1, 0.8); put(ping(1320), T["n75"], 0.4)
put(whoosh(1.0), T["tambang"] - 0.3, 0.6); put(pop(), T["tambang"] - 0.1, 0.6)
t0, t1 = T["tambang"] - 0.1, T["lima"] - 0.5
engine(t0, t1 - t0 + 0.3, 0.45)
k = 0
while t0 + k * 0.24 < t1:
    tk = t0 + k * 0.24; put(tone(180, .05, .002, .04) * .5, tk, 0.7); put(tone(2200, .02, .001, .015) * .15, tk, 0.7); k += 1
for i in range(12): put(tick(), T["n125"] - 0.7 + 0.8 * (1 - (1 - i / 12) ** 2), 1)
put(ping(990), T["n125"], 0.5)
put(whoosh(0.8), T["unjuran"] - 0.2, 0.5); put(impact(.4), T["unjuran"] + 0.2, 0.4)
put(ping(600), T["n190"], 0.5); put(ping(1600), t1, 0.5); boom(t1, 0.5)
# 4 governments, CTA
for i in range(5): put(pop(), T["lima"] - 0.1 + i * 0.12, 0.7)
put(whoosh(1.2), T["landasan"] - 0.1, 0.5)
put(whoosh(1.0), T["jadi"] - 0.15, 0.6); put(ping(1100), T["pelaburan"], 0.4)
put(whoosh(1.0), T["beban"] - 0.45, 0.7); boom(T["beban"] - 0.05, 0.7)
boom(T["siapa2"] - 0.2, 0.5)
for i in range(5): put(pop(), T["siapa2"] + 0.1 + i * 0.1, 0.6)
for i in range(8): put(pop(), T["siapa2"] + 0.7 + i * 0.14, 0.35)
put(ping(990), T["tulis"], 0.5); put(whoosh(1.0), T["end_vo"] + 0.3, 0.4); put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
