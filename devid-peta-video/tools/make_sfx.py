#!/usr/bin/env python3
"""Sound bed for iran-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# 1 hook
put(whoosh(.8), 0.0, .3); put(impact(.5), T["khamis"] + .15, .6); put(whoosh(.8), T["jumaat"] - .5, .4); put(impact(.5), T["jumaat"] + .15, .6)
boom(T["bom"], 1.3); boom(T["bom"] + .25, .6); boom(T["bom"] + .45, .6)
# 2 cities
put(whoosh(1.2), T["amerika"] - .3, .4)
for k, g_ in (("serentak", .6), ("tehran", .7), ("isfahan", .7), ("mashhad", 1.1)): boom(T[k] - (.3 if k == "serentak" else .1), g_)
# 3 measure
put(whoosh(1.6), T["lebih"] - .2, .4)
def count(t, d=1.2, k=16):
    for i in range(k): put(tick(), t + d * (1 - (1 - i / k) ** .5), 1)
count(T["lebih"] + .25); put(ping(990), T["lebih"] + 1.6, .5)
# 4 target
put(whoosh(1.2), T["menurut"] - .2, .4); put(pop(), T["mojtaba"] - .4, .9); put(impact(.6), T["terbunuh"], .7); boom(T["belum2"], .9)
# 5 two cards
put(whoosh(1.0), T["kenapa2"] - .1, .35); put(whoosh(.6), T["trump2"] - .4, .4); put(ping(660), T["nuklear"] - .6, .5); put(whoosh(.6), T["tapi2"] - .2, .4); put(impact(.4), T["tapi2"] + .3, .4)
# 6 America
put(whoosh(2.2), T["skrg"] - .1, .5); put(pop(), T["kalendar"] - .2, .9); put(impact(.6), T["tiga"] + .1, .8); put(ping(1320), T["demokrat"] + .1, .5)
put(impact(.5), T["kebetulan"] + .1, .6); put(impact(.5), T["peluang"], .6); put(impact(.6), T["bukti"] - .3, .7)
# 7 Hormuz
put(whoosh(2.0), T["kenapa3"] - .1, .5); put(ping(880), T["selat"], .5); put(whoosh(.6), T["perlima"] - 2.4, .35); put(ping(1100), T["perlima"], .5); put(whoosh(.6), T["sebelum2"] - .2, .35); count(T["sembilan"] - 1, 1.0); put(impact(.5), T["sembilan"] + .1, .6)
# 8 gold
put(whoosh(1.0), T["jadi"] - .2, .35); put(impact(.6), T["tentu"] - .25, .8); put(pop(), T["mac"] - .2, .8); count(T["jatuh2"] - .4); boom(T["belas"], .9)
# 9 ending
put(whoosh(1.0), T["korang"] - .5, .35); put(pop(), T["ancaman2"] - .2, 1); put(pop(), T["masa"] - .2, 1); put(ping(990), T["komen"], .5)
put(whoosh(.8), T["end_vo"] + .3, .3); put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = np.tanh(out / pk * 1.6); out = out / np.max(np.abs(out)) * .85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
