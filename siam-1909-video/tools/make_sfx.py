#!/usr/bin/env python3
"""Sound bed for siam-1909-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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

# low drone under everything (soft, with harmonics so phones play it)
n = N; tt = np.arange(n) / SR
drone = sum(np.sin(2 * np.pi * f * tt + k) / k for k, f in enumerate([55, 110, 165, 220], 1))
drone *= (0.6 + 0.4 * np.sin(2 * np.pi * tt / 9)) * env(n, 2.0, 2.5)
put(drone * 0.035, 0, 1)

def boom(t, g=0.9):
    n = int(1.2 * SR); tt = np.arange(n) / SR
    put(np.sin(2 * np.pi * (110 * np.exp(-tt * 3) + 38) * tt) * np.exp(-tt * 2.4), t, g); put(impact(.8), t, g * 0.8)
def paper(t, g=0.45): put(lp(noise(.7), 3000) * env(int(.7 * SR), .05, .35), t, g)
def drop(t): put(whoosh(.9), t - 0.45, 0.35); put(impact(.4), t, 0.45)
def scratch(t, d=0.8, g=0.35):  # pen on paper
    s = noise(d); tt = np.arange(len(s)) / SR
    s = (s - lp(s, 1500)) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt) ** 2) * env(len(s), .03, .2); put(s, t, g)
def sparkle(t, g=0.3):
    for i, f in enumerate([1760, 2349, 2637, 3136, 3520]): put(tone(f, .35, .002, .3) * .5, t + 0.07 * i, g)
# hook: fly-in, three states light up, gold trees travel to Bangkok
put(whoosh(1.8), 0.0, 0.45); put(ping(880), 0.4, 0.3)
for i, k in enumerate(["kedah", "kelantan", "terengganu"]): put(pop(), T[k] - 0.1, 0.7); put(ping(660 + 220 * i), T[k] - 0.05, 0.25)
put(pop(), 3.0, 0.6); sparkle(T["hantar"] - 0.1, 0.3); put(whoosh(1.6), T["hantar"] - 0.1, 0.3); put(ping(1320), T["raja"], 0.35)
# today: blue + border, what changed, signature, 1909
put(whoosh(1.6), T["hari1"] - 0.3, 0.45); put(tone(330, .6, .01, .5) * .4, T["hari1"], 1); put(pop(), T["apa"] - 0.15, 0.7)
scratch(T["tt1"] - 0.05, 0.9, 0.4); boom(T["y1909"] - 0.06, 1.0); put(tone(3200, .35, .001, .3) * .3, T["y1909"], 1)
# bunga emas photo, chips, two readings
put(whoosh(1.6), T["emas_tu"] - 0.5, 0.45); drop(T["emas_tu"] + 0.05); sparkle(T["bunga"] - 0.1, 0.22)
put(pop(), T["bunga"] - 0.1, 0.7); put(pop(), T["setiap"] - 0.1, 0.7); put(pop(), T["sejarawan"] - 0.15, 0.5)
put(pop(), T["persahabatan"] - 0.15, 0.8); put(pop(), T["atau"] - 0.1, 0.5); put(pop(), T["naungan"] - 0.15, 0.8)
# treaty, signatures, King Chulalongkorn, four states
drop(T["mac"] + 0.05); paper(T["mac"] + 0.1, 0.45); put(impact(.4), T["y1909b"], 0.4); scratch(T["tt2"], 0.6, 0.3); drop(T["british1"] + 0.05)
put(pop(), T["serahkan"] - 0.1, 0.7)
for i, k in enumerate(["kedah2", "kelantan2", "terengganu2", "perlis"]): put(pop(), T[k] - 0.12, 0.7); put(ping(660 + 165 * i), T[k] - 0.1, 0.25)
# exchange, Sultan of Kedah, scale
put(whoosh(1.6), T["sebagai"] - 0.4, 0.45); put(pop(), T["sebagai"] - 0.1, 0.8); drop(T["pertukaran"] - 0.05); put(ping(990), T["pertukaran"], 0.35)
put(pop(), T["lepaskan"] - 0.2, 0.8); put(tone(1320, .5, .002, .45) * .3, T["mahkamah"], 1)
# border redrawn, Golok, Setul -> Satun, Patani
put(whoosh(1.8), T["garisan"] - 0.4, 0.45); put(pop(), T["garisan"] - 0.1, 0.5); scratch(T["garisan"], 2.0, 0.35)
put(pop(), T["sungai1"] - 0.1, 0.7); drop(T["sungai1"] - 0.05); put(pop(), T["setul"] - 0.1, 0.8); put(ping(880), T["setul"], 0.3)
put(pop(), T["kekal1"] - 0.1, 0.6); put(ping(1320), T["satun"] - 0.1, 0.4); put(pop(), T["satun"] - 0.1, 0.7); put(pop(), T["patani1"] - 0.1, 0.8)
# 1943-1945
put(whoosh(1.8), T["tahun1943"] - 0.4, 0.45); put(impact(.5), T["y1943"] - 0.1, 0.6); put(pop(), T["y1943"] - 0.1, 0.6)
put(lp(noise(1.0), 700) * env(int(1.0 * SR), .2, .5) * .5, T["jepun"] - 0.1, 1); put(pop(), T["jepun"] - 0.1, 0.7)
for i in range(6): put(tick(), T["dua_tahun"] + 0.1 * i, 1.0)
put(pop(), T["dua_tahun"] + 0.3, 0.7); boom(T["kembali"] - 0.05, 0.6); put(ping(1320), T["kembali"], 0.4)
# today: border glows, 600+ km
put(whoosh(1.8), T["dan_hari"] - 0.3, 0.45); put(lp(noise(1.6), 2500) * env(int(1.6 * SR), .2, .6) * .3, T["dan_hari"] + 0.5, 1)
for i in range(10): put(tick(), T["n600"] - 0.2 + 0.08 * i, 1.0)
boom(T["n600"] + 0.6, 0.55); put(pop(), T["perlis2"] - 0.15, 0.7); put(pop(), T["kelantan4"] - 0.1, 0.7); put(ping(990), T["masih8"] - 0.1, 0.4)
# ending: dive to Sungai Golok, two banks, passports, poll
put(whoosh(2.4), T["di_dua"] - 0.2, 0.5); put(pop(), T["tebing"] - 0.1, 0.7); put(pop(), T["tebing"] + 0.2, 0.7)
put(pop(), T["loghat"] - 0.1, 0.8); put(pop(), T["juadah"] - 0.1, 0.8); put(whoosh(.9), T["pasport"] - 0.5, 0.4); put(impact(.4), T["pasport"] + 0.1, 0.4)
put(pop(), T["satu_sungai"] - 0.1, 0.8); put(impact(.5), T["dua_negara"] - 0.1, 0.55); put(ping(880), T["dua_negara"], 0.35)
put(pop(), T["kau"] - 0.1, 0.8); put(pop(), T["kau"] + 0.15, 0.8); put(ping(990), T["komen"] - 0.3, 0.4)
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
