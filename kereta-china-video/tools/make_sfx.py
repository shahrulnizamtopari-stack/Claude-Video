#!/usr/bin/env python3
"""Sound bed for ecrl-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
drone[int(T["kalau"] * SR):] = 0  # dead stop on the final question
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
# HOOK: Whoosh flies in, gauges, VS slam
put(whoosh(1.8), 0.0, 0.6); engine(0.1, 1.6, 0.25)
for i in range(16): put(tick(), 1.6 + 1.1 * (1 - (1 - i / 16) ** 2), 1)
put(impact(.5), T["n350"], 0.7)
put(whoosh(1.4), T["mal1"] - 0.3, 0.5); engine(T["ecrl1"] - 0.8, 1.4, 0.25); boom(T["ecrl1"], 0.9); glass(T["ecrl1"] + 0.05, 0.5)
for i in range(10): put(tick(), T["separuh"] - 1.0 + 1.0 * (1 - (1 - i / 10) ** 2), 1)
put(impact(.4), T["separuh"], 0.5)
# question slam
zap(T["ketinggalan"] - 0.6, 0.6); boom(T["ketinggalan"] - 0.5, 0.8); put(pop(), T["atau"], 0.8); put(impact(.5), T["bijak"], 0.6)
# Whoosh 45 min
put(whoosh(1.6), T["whoosh1"] - 0.2, 0.6); put(whoosh(2.2), T["jakarta"], 0.5)
for i in range(14): put(tick(), T["n45"] - 1.2 + 1.2 * (1 - (1 - i / 14) ** 2), 1)
put(ping(1320), T["n45"], 0.6)
# cost
put(pop(), T["tapi"], 0.8)
for i in range(12): put(tick(), T["n7"] - 0.1 + 0.8 * (1 - (1 - i / 12) ** 2), 1)
boom(T["n30"], 0.85)
for i in range(8): put(lp(noise(.12), 4000) * env(int(.12 * SR), .005, .1) * .5, T["n30"] + 0.15 * i, 0.6)
put(pop(), T["hutang"] - 0.1, 0.8); put(impact(.4), T["beban"], 0.6)
# whip pan to Malaysia
put(whoosh(1.0), T["ecrl2"] - 0.4, 0.9); put(whoosh(1.4), T["ecrl2"], 0.4); engine(T["ecrl2"] + 0.2, 1.8, 0.2)
put(pop(), T["ecrl2"] + 0.5, 0.7)
for i in range(12): put(tick(), T["n50"] - 0.2 + 0.9 * (1 - (1 - i / 12) ** 2), 1)
boom(T["n50"] + 0.3, 0.6); put(impact(.5), T["lagi"], 0.8); glass(T["lagi"] + 0.05, 0.4)
# plot twist per km
scratch(T["tunggu"] - 0.05, 0.75); put(whoosh(1.2), T["tunggu"] + 0.3, 0.45)
put(ping(990), T["whoosh2"], 0.5); put(pop(), T["n142"], 0.8); put(ping(660), T["ecrl3"], 0.5); put(pop(), T["n665"], 0.8)
put(ping(880), T["kota"], 0.3); put(ping(880), T["pelabuhan"], 0.3)
engine(T["kira"], 2.6, 0.45)
for i in range(16): put(tick(), T["kira"] + 0.2 + 1.6 * (1 - (1 - i / 16) ** 2), 1)
boom(T["ganda"], 0.95)
# cargo
put(whoosh(1.3), T["kenapa"] - 0.2, 0.5); put(impact(.4), T["n160"], 0.5); put(pop(), T["sebab"] - 0.1, 0.8)
put(impact(.5), T["kargo1"], 0.6); engine(T["kargo1"], 2.0, 0.3)
for i in range(20): put(pop(), T["satu"] + 0.08 * i, 0.25)
for i in range(14): put(tick(), T["n79"] - 0.3 + 0.8 * (1 - (1 - i / 14) ** 2), 1)
put(whoosh(1.2), T["lori"] - 0.1, 0.7); engine(T["lori"] + 0.2, 2.4, 0.55)
# philosophies
put(whoosh(1.2), T["indo3"] - 0.3, 0.6); put(impact(.5), T["prestij"], 0.6)
put(whoosh(1.2), T["mal3"] - 0.3, 0.6); put(impact(.5), T["ekonomi"], 0.6); put(ping(1100), T["timur"], 0.35); put(ping(1100), T["barat"], 0.35)
# CTA
boom(T["kalau"] - 0.1, 0.6); put(pop(), T["laju2"] - 0.3, 0.9); put(pop(), T["sederhana"] - 0.3, 0.9)
put(pop(), T["sederhana"] + 0.8, 0.6); put(pop(), T["sederhana"] + 1.3, 0.6)
put(ping(990), T["buktikan"], 0.5); put(whoosh(1.0), T["end_vo"] + 0.3, 0.4); put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
