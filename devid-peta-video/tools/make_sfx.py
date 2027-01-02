#!/usr/bin/env python3
"""Sound bed for devid-peta-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
j0, j1 = int((T["sebab"] - .3) * SR), int((T["jadi2"] - .1) * SR); drone[j0:j1] *= .25  # quiet bed under the child beat
put(drone * 0.035, 0, 1)

def boom(t, g=0.9):
    n = int(1.2 * SR); tt = np.arange(n) / SR
    put(np.sin(2 * np.pi * (110 * np.exp(-tt * 3) + 38) * tt) * np.exp(-tt * 2.4), t, g); put(impact(.8), t, g * 0.8)
def count(t, d=1.2, k=16):
    for i in range(k): put(tick(), t + d * (1 - (1 - i / k) ** .5), 1)
def hit(t, g=.6, d=.5): put(impact(d), t, g)
def wh(t, g=.4, d=.8): put(whoosh(d), t, g)
# 0 hook
wh(0, .3); hit(.02, .6); hit(T["tentera"], .5); boom(T["politik"], 1.2)
# 1 Subang
wh(T["tujuh"] - .2, .5, 1.3); hit(T["tujuh"] + .25, .6); put(ping(880), T["subang"] - .6, .5); wh(T["hampir"] - .2, .35, .5); count(T["hampir"], 1.0); hit(T["sembilan"], .6)
for i in range(5): put(pop(), T["dijumpai"] - .5 + i * .1, .7)
# 2 one tonne
wh(T["kini"] - .1, .45, 1.2); count(T["rampasan"], 1.1, 24); boom(T["tan"], .9); put(ping(1100), T["nilainya"] + .5, .5); hit(T["nilainya"] + .6, .4)
# 3 people
wh(T["tiga"] - .2, .3); count(T["tiga"], 1.0, 20); count(T["tiga2"], .5, 13); hit(T["tiga2"] + .5, .6)
# 4 Devid
wh(T["satu2"] - .1, .5, 1.6); wh(T["devid"] - .4, .35, .5); hit(T["devid"], .7); hit(T["devid"] + .5, .5); put(ping(880), T["kalabakan"] - .5, .5)
# 5 Tarakan
wh(T["dia"] - .1, .45, 1.2); wh(T["ditangkap"], .3, .5); boom(T["tarakan"], .7); wh(T["dan"] - .2, .35, .5); boom(T["sosma"], 1.0); put(ping(420), T["sosma"] + .02, .6)
# 6 two answers
wh(T["umno2"] - .1, .45, 1.1); hit(T["umno2"] + .35, .4); wh(T["parti"] - .2, .35, .5); hit(T["parti"] + .2, .4); put(ping(660), T["diluluskan"], .4)
# 7 transcript
wh(T["kenapa"] - .1, .4); hit(T["kenapa"] + .2, .5); wh(T["transkrip"] - .5, .45, .7)
for i in range(5): put(pop(), T["transkrip"] + .15 + i * .45, .6)
boom(T["disahkan"] - .15, 1.0)
# 8 funds
wh(T["polis2"] - .15, .5, 1.6); put(pop(), T["polis2"] + .85, .8); put(ping(660), T["dana"], .5)
for k in ("tiada", "tiada2"): put(pop(), T[k] - .05, .9); hit(T[k], .35)
# 9 penalties
wh(T["tapi3"] - .1, .45, 1.2); hit(T["mainmain"], .7); wh(T["aset2"] - .2, .3, .5); put(ping(1760), T["dibekukan"], .6); hit(T["dibekukan"], .6); wh(T["kalau"] - .3, .35)
wh(T["terlibat"] + .4, .3, .5); hit(T["dibatalkan"], .7); boom(T["diharamkan"], 1.1); boom(T["dibubarkan"], 1.3)
# 10 child: almost silent, only the swing creaks
def creak(t, g):
    d = .5; n_ = int(d * SR); q = np.arange(n_) / SR; f = 620 + 90 * np.sin(2 * np.pi * 1.6 * q); put(np.sin(2 * np.pi * np.cumsum(f) / SR) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 38 * q))) * env(n_, .15, .3), t, g)
for i in range(3): creak(T["sebab"] + .5 + i * 1.46, .07)
# 11 question and outro
wh(T["jadi2"] - .1, .35); hit(T["siapa"], .7); put(pop(), T["siapa"] + .25, 1); put(pop(), T["siapa"] + .6, 1); put(ping(990), T["komen"], .5)
wh(T["end_vo"] + .8, .3); put(pop(), T["end_vo"] + 2.1, 1); put(pop(), T["end_vo"] + 2.6, 1)
pk = np.max(np.abs(out)); out = np.tanh(out / pk * 1.6); out = out / np.max(np.abs(out)) * .85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
