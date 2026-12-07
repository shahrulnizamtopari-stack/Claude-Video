#!/usr/bin/env python3
"""Sound bed for nomad-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# HOOK: win, then the twist
def chime(t, g=0.5):
    for k, f in enumerate([784, 988, 1175, 1568]): put(ping(f), t + 0.06 * k, g)
def coin(t, g=0.4): put(tone(1975, .08, .001, .06), t, g); put(tone(2637, .35, .001, .3), t + 0.07, g)
put(whoosh(1.0), T["menang"] - 0.6, 0.5); boom(T["menang"] + 0.35, 0.9); chime(T["menang"] + 0.4, 0.6); glass(T["menang"] + 0.4, 0.35)
scratch(T["tapi1"] - 0.05, 0.7); put(tone(220, .9, .01, .8) * .5 + tone(207, .9, .01, .8) * .5, T["tapi1"] + 0.05, 0.5); put(impact(.6), T["tapi1"] - 0.03, 0.6)
# INDEX: pull out, dots, planes
put(whoosh(1.4), T["ada"] - 0.5, 0.6); put(pop(), T["rumavi"] - 0.4, 0.8)
for k in range(24): put(tick(), T["n192"] - 0.2 + k * 0.055, 0.8)
put(ping(1320), T["n192"] + 1.0, 0.7)
for k in range(5): put(whoosh(0.9), T["pindah"] - 1.8 + k * 0.35, 0.25)
# PODIUM
put(whoosh(1.2), T["keseluruhan"] - 0.4, 0.5)
for t0 in (T["singapura"] - 0.1, T["estonia"] - 0.1, T["n3"] - 0.15): put(impact(.4), t0 + 0.1, 0.5); put(pop(), t0, 0.8)
put(pop(), T["singapura"] + 0.4, 0.7)
# CHAMPION
put(whoosh(1.0), T["tapi2"] - 0.5, 0.5); put(pop(), T["pesara"] - 0.15, 0.9); put(pop(), T["nomad"] - 0.6, 0.9)
boom(T["juara"] - 0.08, 0.8); chime(T["juara"], 0.6); glass(T["juara"], 0.3)
# REASONS: polaroids + ticks
put(whoosh(1.0), T["kenapa"] - 0.4, 0.5)
for t0, tk in [(T["hidup"], T["hidup"] + 0.5), (T["makan"], T["makan"] + 0.4), (T["hospital"], T["harga"]), (T["visa"], T["visa"] + 0.8)]:
    put(pop(), t0 - 0.15, 0.9); put(lp(noise(.12), 3000) * env(int(.12 * SR), .001, .1) * .5, t0 - 0.12, 0.6); put(ping(1568), tk, 0.45)
# WAIT: record scratch, visa doc
scratch(T["tunggu"] - 0.1, 0.9); put(impact(.7), T["tunggu"] - 0.05, 0.7); put(whoosh(0.9), T["tunggu"] + 0.1, 0.4)
put(lp(noise(.3), 2500) * env(int(.3 * SR), .01, .25) * .5, T["visa2"] - 0.3, 0.6)
put(lp(noise(.25), 5000) * env(int(.25 * SR), .005, .2) * .6, T["disember"] + 0.2, 0.6)
for k in range(12): put(tick(), T["n36"] - 0.1 + k * 0.06, 0.7)
boom(T["n36"] + 0.7, 0.5)
put(pop(), T["itu"] - 0.2, 0.8)
for k in range(14): coin(T["n12"] - 0.2 + k * 0.07, 0.15)
boom(T["n12"] + 0.8, 0.6)
# WAGES
put(whoosh(1.2), T["gaji"] - 0.5, 0.5)
for t0 in (T["gaji"] - 0.1, T["rm2940"] - 0.2, T["rm1800"] - 0.3): put(pop(), t0, 0.7)
put(impact(.6), T["rm2940"], 0.5); zap(T["kelantan"] - 0.1, 0.5); boom(T["rm1800"], 0.7)
put(pop(), T["rm2940"] + 1.3, 0.8)
# MEME
put(impact(.5), T["patutlah"] - 0.05, 0.7); put(tone(330, .25, .005, .2), T["patutlah"], 0.3); put(tone(415, .35, .005, .3), T["patutlah"] + 0.18, 0.3)
put(pop(), T["gajidolar"] - 0.6, 0.9)
for k in range(10): coin(T["gajidolar"] + k * 0.18, 0.18)
put(pop(), T["kita2"] - 0.1, 0.9)
for k, f in enumerate([392, 370, 349, 262]): put(tone(f, .45 if k < 3 else .9, .01, .35 if k < 3 else .8) * .5, T["kita2"] + 0.25 + 0.4 * k, 0.45)
# CTA
put(whoosh(1.0), T["jadi"] - 0.6, 0.6); put(impact(.5), T["jadi"] - 0.12, 0.5); put(whoosh(0.8), T["atau"] - 0.5, 0.5); put(impact(.5), T["atau"] - 0.3, 0.5)
put(pop(), T["komen"] + 0.2, 0.9); put(ping(1175), T["komen"] + 0.45, 0.5); put(ping(1568), T["cukup"] - 0.8, 0.5)
put(whoosh(1.0), T["end_vo"] + 0.1, 0.5); put(pop(), T["end_vo"] + 1.6, 0.8); put(pop(), T["end_vo"] + 2.1, 0.8)
pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
