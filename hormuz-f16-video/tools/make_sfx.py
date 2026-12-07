#!/usr/bin/env python3
"""Sound bed for hormuz-f16-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# hook photo: jet roar + title slam, flash cut
n = int(3.4 * SR); tt = np.arange(n) / SR
roar = lp(noise(3.4), 700) * env(n, .4, 1.2) * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 3.4))
put(roar, 0.0, 0.5); boom(T["jatuh"] - 0.1, 0.7)
put(whoosh(0.8), T["mengejutkan"] - 0.6, 0.5); put(impact(.4), T["mengejutkan"] - 0.2, 0.6)
# missile launch -> hit
ms = T["mengejutkan"] + 0.5; d = T["tembak"] - ms
n = int(d * SR); tt = np.arange(n) / SR
put(lp(noise(d), 2500) * np.linspace(0.2, 1, n) * 0.7, ms, 1); put(np.sin(2 * np.pi * (600 + 900 * tt / d) * tt) * 0.08 * env(n, .05, .1), ms, 1)
boom(T["tembak"], 1.0); put(impact(1.0), T["tembak"] + 0.05, 0.7); boom(T["pesawat"] - 0.1, 0.6)
# eject + rescue
put(whoosh(1.6), T["empat"] - 0.4, 0.45); put(pop(), T["empat"] - 0.2, 0.8); put(whoosh(1.0), (T["empat"] + 3.3), 0.4); put(ping(880), T["oman"] - 0.2, 0.4)
for i in range(6): put(lp(noise(.5), 600) * env(int(.5 * SR), .1, .35) * .5, T["lebih1"] + i * 0.5, 1)
put(pop(), T["sejam"] - 0.1, 0.8)
for i in range(int((T["tapi1"] - T["sejam"]) / 0.25)): put(tick(), T["sejam"] + i * 0.25, 1)
put(whoosh(1.0), T["bot"] - 0.7, 0.5); put(impact(.4), T["bot"] - 0.6, 0.5)
# plot twist
put(whoosh(1.6), T["tapi1"] - 0.2, 0.45); boom(T["tapi1"] + 0.1, 0.8); put(impact(.6), T["tiga"], 0.7)
put(ping(1100), T["mula"] - 0.1, 0.5); put(ping(880), T["media"] - 0.2, 0.4); put(pop(), T["media"] - 0.2, 0.7)
put(lp(noise(.3), 3000) * env(int(.3 * SR), .002, .25) * .8, T["tarik"], 1); boom(T["tarik"] + 0.3, 0.7); put(ping(1100), T["tarik"], 0.4); put(pop(), T["bukan"] - 0.1, 0.9)
put(whoosh(1.2), T["dua"] - 0.2, 0.4); put(ping(1100), T["dua"], 0.5); put(pop(), T["centcom"] - 0.3, 0.8); put(tone(1600, .9, .2, .5) * .08, T["sasaran"] - 0.1, 1)
# pentagon
put(whoosh(1.4), T["pentagon"] - 0.2, 0.4); put(impact(.5), T["istilah"] - 0.2, 0.6); put(lp(noise(.25), 3000) * env(int(.25 * SR), .002, .2), T["dibuang"], 1); boom(T["dibuang"], 0.5)
put(pop(), T["jurucakap"] - 0.3, 0.8); put(impact(.5), T["ganti"] - 0.2, 0.6); put(ping(1320), T["ganti"], 0.5)
# context
put(whoosh(1.6), T["masa"] - 0.2, 0.45); put(pop(), T["masa"] - 0.1, 0.7)
for i in range(3): put(lp(noise(1.2), 1400) * env(int(1.2 * SR), .1, .6) * .5, T["dron"] - 0.3 + i * 0.15, 1)
put(whoosh(0.8), T["kapal"] - 0.6, 0.5); put(impact(.5), T["kapal"] - 0.5, 0.5)
put(whoosh(2.0), T["mac"] - 0.3, 0.5); put(whoosh(0.8), T["f15"] - 0.6, 0.4); put(impact(.5), T["f15"] - 0.5, 0.5); put(ping(880), T["kuwait"] - 0.3, 0.4); boom(T["silap"] - 0.1, 0.8)
# oil
put(whoosh(2.4), T["kenapa"], 0.5); put(pop(), T["perlima"] - 0.4, 0.8)
for i in range(12): put(tick(), T["perlima"] + 1.2 * (1 - (1 - i / 12) ** 2), 1)
put(ping(990), T["perlima"] + 0.3, 0.4)
# ending
put(whoosh(2.0), T["tapi2"] - 0.2, 0.45); put(pop(), T["penganalisis"] - 0.2, 0.8); boom(T["siasatan"] - 0.1, 0.6)
put(pop(), T["silap2"] - 0.3, 0.9); put(pop(), T["disorok"] - 0.6, 0.9); boom(T["disorok"] - 0.2, 0.5); put(ping(990), T["komen"], 0.5)
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
