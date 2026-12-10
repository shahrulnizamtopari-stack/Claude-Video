#!/usr/bin/env python3
"""Sound bed for laju-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# hook
put(whoosh(1.6), 0.0, 0.4); put(ping(880), 0.4, 0.35); put(impact(.5), 0.15, 0.4); put(pop(), T["laju"] - 0.15, 0.9); boom(T["laju"], 0.6); put(pop(), T["bergelut"] - 0.25, 0.9); put(impact(.4), T["bergelut"] - 0.2, 0.4)
# AirBorneo
put(whoosh(1.0), T["tengok"] - 0.2, 0.3)
n = int(3.2 * SR); tt = np.arange(n) / SR; put(lp(noise(3.2), 700) * np.sin(np.pi * tt / 3.2) * 0.5, T["maswings"] - 0.3, 1)
for k in ["maswings", "airborneo"]: put(ping(990), T[k], 0.35)
put(pop(), T["airborneo"] - 0.3, 0.8); put(impact(.5), T["airborneo"] - 0.25, 0.4)
# bank + percuma
put(whoosh(1.2), T["pemegang"] - 0.5, 0.35); put(pop(), T["pemegang"] - 0.3, 0.8)
for i in range(14): put(tick(), T["p31"] - 0.4 + 0.8 * (1 - (1 - i / 14) ** 2), 1)
put(pop(), T["mulai"] - 0.2, 0.8); put(ping(1320), T["percuma"], 0.45); put(ping(1760), T["percuma"] + 0.12, 0.3)
# Sabah blackout
put(whoosh(2.0), T["sabah2"], 0.45)
for i in range(8): put(ping(1100 + 60 * i), T["menara"] - 0.2 + i * 0.06, 0.12)
boom(T["tumbang"], 1.0); n = int(.5 * SR); put(lp(noise(.5), 3000) * env(n, .001, .45) * 0.6, T["tumbang"] + 0.05, 1)
for i in range(8): put(tone(220 - 12 * i, .18, .002, .16) * .5, T["lapan"] + i * 0.18, 1)
put(pop(), T["lapan"] - 0.15, 0.7); put(impact(.7), T["bergelap"], 0.6)
# water + poverty
put(whoosh(1.2), T["kota"] - 0.5, 0.35); put(pop(), T["putus"] - 0.3, 0.8); put(pop(), T["dosm"] - 0.2, 0.8)
for i in range(12): put(tick(), T["miskin"] - 0.5 + 0.9 * (1 - (1 - i / 12) ** 2), 1)
boom(T["miskin"] + 0.3, 0.6)
# politik
put(whoosh(1.6), T["jadi1"] - 0.2, 0.45); boom(T["puncanya"] - 0.1, 0.9)
put(pop(), T["sarawak6"] - 0.1, 0.8); put(ping(990), T["n6"], 0.4); put(pop(), T["sabah16"] - 0.2, 0.8)
for i in range(16): put(tick(), T["n16"] - 0.9 + 1.0 * (1 - (1 - i / 16) ** 2), 1)
put(impact(.6), T["n16"] + 0.1, 0.6)
# lompat parti
put(whoosh(1.4), T["tahun94"] - 0.6, 0.4)
for k in ["tahun94", "y2018"]: put(ping(880), T[k], 0.4)
for i in range(10):
    d = .12; n2 = int(d * SR); tt2 = np.arange(n2) / SR; put(np.sin(2 * np.pi * (300 + 900 * tt2 / d) * tt2) * env(n2, .002, .1) * .35, T["tahun94"] + 0.37 * i, 1)
put(ping(1320), T["y2018"] + 1.4, 0.4); boom(T["lompat"] - 0.05, 0.9)
# twist + duit
put(whoosh(1.8), T["tapi2"] - 0.2, 0.45); put(impact(.6), T["bukan"], 0.6); put(pop(), T["empangan"] - 0.1, 0.8)
n = int(1.6 * SR); put(lp(noise(1.6), 500) * env(n, .3, .8) * 0.4, T["empangan"], 1)
put(pop(), T["cukai"] - 0.2, 0.7); put(ping(990), T["y2019"], 0.35); put(pop(), T["bajet"] - 0.3, 0.8)
put(whoosh(.8), T["rm13"] - 0.3, 0.3); put(ping(1320), T["rm13"] + 0.5, 0.4); put(whoosh(.8), T["rm64"] - 0.3, 0.3); put(tone(440, .4, .005, .35) * .4, T["rm64"] + 0.5, 1)
# ending
put(whoosh(1.0), T["jadi2"] - 0.2, 0.35); put(pop(), T["politik2"] - 0.5, 0.9); put(pop(), T["duit"] - 0.3, 0.9); put(ping(990), T["komen"], 0.45)
put(whoosh(1.0), T["end_vo"] + 0.3, 0.35); put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
