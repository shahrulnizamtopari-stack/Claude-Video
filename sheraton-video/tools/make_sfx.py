#!/usr/bin/env python3
"""Sound bed for sheraton-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
put(whoosh(2.0), 0.0, 0.45); put(ping(880), T["hotel"] - 0.3, 0.5); put(impact(.5), T["hotel"], 0.45)
boom(T["runtuh"], 0.9); put(lp(noise(.4), 4000) * env(int(.4 * SR), .001, .35), T["runtuh"], 0.6)
for i in range(8): put(tick(), T["tujuh"] - 0.1 + 2.2 * i / 8, 1.2)
put(impact(.6), T["tujuh"], 0.6); put(pop(), T["tanpa"] + 0.7 - 0.2, 0.9)
# 2018
put(whoosh(1.4), T["ingat"] - 0.2, 0.4); put(impact(.4), T["tunm"] + 0.15, 0.5); put(impact(.4), T["janji"] + 0.15, 0.5); put(pop(), T["janji"] + 0.3, 0.8)
put(impact(.5), T["tapi"], 0.5); put(ping(660), T["tiga"], 0.5)
# punca 1-3
for k in ("p1", "p2", "p3"): put(pop(), T[k] - 0.2, 0.9); put(tone(330, .35, .005, .3) * .35, T[k] - 0.2, 1)
put(pop(), T["tarikh"] - 0.2, 0.8); put(lp(noise(.25), 3000) * env(int(.25 * SR), .002, .2), T["ditetapkan"], 0.6); put(pop(), T["duahari"] - 0.2, 0.7)
put(lp(noise(.5), 5000) * env(int(.5 * SR), .001, .45), T["terpulang"] - 0.2, 0.4)
boom(T["berpecah"], 0.7); put(impact(.4), T["kemanwar"] + 0.15, 0.5); put(impact(.4), T["azmin"] + 0.05, 0.5); put(pop(), T["lawan"] - 0.1, 0.9)
put(whoosh(1.6), T["melayu"], 0.4); put(ping(880), T["piai"] - 0.3, 0.5)
for i in range(20): put(tick(), T["piai"] - 0.1 + 1.2 * (1 - (1 - i / 20) ** 2), 0.8)
for k in ("umno", "bergabung", "muafakat"): put(pop(), T[k] - 0.2, 0.8)
put(pop(), T["bersatu"] - 0.2, 0.7)
# hari 1
put(whoosh(1.6), T["ahad"] - 0.2, 0.45); put(impact(.5), T["ahad"], 0.5); put(impact(.4), T["pemimpin"] - 0.4, 0.4)
for d in (0.6, 1.3, 1.8, 2.4): put(pop(), T["pemimpin"] + d, 0.8)
put(ping(990), T["sheraton"], 0.4); boom(T["langkah"] - 0.1, 0.6)
# hari 2
put(whoosh(1.2), T["esok"] - 0.2, 0.4); boom(T["runtuh2"], 0.9); put(lp(noise(.4), 4000) * env(int(.4 * SR), .001, .35), T["runtuh2"], 0.6)
for k in ("letak", "bersatu2", "azmin2"): put(impact(.4), T[k] - 0.4, 0.55); put(tone(220, .3, .003, .25) * .4, T[k] - 0.4, 1)
put(tone(196, 1.0, .02, .9) * .4, T["hilang"] - 0.3, 1); boom(T["majoriti"], 0.8)
# hari 3-4
put(whoosh(1.6), T["lepas"], 0.4); put(ping(1320), T["sejarah"], 0.4); put(impact(.5), T["agong"] - 0.3, 0.5)
for i in range(24): put(tick(), T["n221"] - 0.6 + 1.0 * (1 - (1 - i / 24) ** 2), 0.8)
put(ping(880), T["n221"] + 0.4, 0.4)
# hari 6-7
put(whoosh(1.4), T["sabtu"] - 0.2, 0.4); put(pop(), T["umumkan"], 0.8); put(impact(.5), T["muhyiddin"] - 0.3 + 0.45, 0.6)
put(pop(), T["esok2"], 0.8); put(pop(), T["angkat"] - 0.3, 0.8); put(tone(523, .6, .01, .5) * .3 + tone(784, .6, .01, .5) * .2, T["kelapan"], 1)
# domino
put(whoosh(1.2), T["tapi2"] - 0.2, 0.4)
for i in range(12): put(tick(), T["n18"] - 0.6 + 0.7 * i / 12, 0.9)
put(impact(.4), T["umno2"] - 0.3 + 0.4, 0.5); boom(T["tarik"], 0.6); put(impact(.5), T["ismail"] + 0.4, 0.55); put(pop(), T["ke9"] - 0.3, 0.9)
# twist
put(whoosh(1.6), T["hasil"] - 0.2, 0.45); put(impact(.5), T["y2022"] - 0.2, 0.5)
for i in range(26): put(tick(), T["anti"] - 0.5 + 1.2 * (1 - (1 - i / 26) ** 2), 0.8)
put(impact(.5), T["bantah"], 0.6); put(ping(990), T["bantah"] + 0.1, 0.5); boom(T["hilangk"], 0.8)
# ending
put(whoosh(1.6), T["jadi"] - 0.2, 0.45); put(pop(), T["sah"] - 0.3, 0.9); put(pop(), T["khianat"] - 0.3, 0.9); put(ping(990), T["komen"], 0.5)
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
