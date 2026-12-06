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
# HOOK: dots, counters, bar race
put(whoosh(1.4), 0.0, 0.4)
for i in range(17): put(pop(), T["n1600"] - 0.5 + i * 0.05, 0.35)
for i in range(10): put(tick(), T["n1600"] - 0.5 + 0.9 * (1 - (1 - i / 10) ** 2), 1)
put(impact(.4), T["y2018"], 0.5)
zap(T["tahunni"] - 0.1, 0.6); boom(T["n50"] - 0.05, 0.9)
for i in range(30): put(pop(), T["n50"] - 0.35 + i * 0.037, 0.3)
for i in range(18): put(tick(), T["n50"] - 0.35 + 1.1 * (1 - (1 - i / 18) ** 2), 1)
engine(T["dah"] - 0.1, 1.6, 0.35); put(impact(.5), T["honda"] + 0.05, 0.7); put(ping(1320), T["honda"] + 0.1, 0.5)
# VS split
put(whoosh(1.2), T["berita"] - 0.3, 0.7); put(pop(), T["berita"], 0.6)
put(whoosh(1.2), T["atau1"] - 0.3, 0.6); boom(T["atau1"] - 0.1, 0.7); glass(T["atau1"], 0.3)
put(impact(.5), T["bunuh"] - 0.05, 0.9); glass(T["bunuh"], 0.5)
# spec battle
put(whoosh(1.0), T["jujur"] - 0.2, 0.5); put(pop(), T["n100a"] - 0.1, 0.8); put(impact(.4), T["spek"] - 0.05, 0.6)
scratch(T["sekarang"] - 0.15, 0.5); put(whoosh(1.0), T["sekarang"] - 0.1, 0.6)
for k in ["byd", "chery", "jaecoo", "geely1"]: put(pop(), T[k] - 0.1, 0.8)
put(whoosh(1.0), T["byd"] - 0.1, 0.4); engine(T["byd"], 1.2, 0.25); put(whoosh(1.0), T["jaecoo"] - 0.1, 0.35)
put(ping(990), T["n100b"] - 0.2, 0.5); put(ping(1100), T["n100b"] + 0.1, 0.5)
for k, f in [("skrin", 880), ("mewah", 990), ("ciri", 1180)]: put(ping(f), T[k] + (0.2 if k == "ciri" else 0), 0.55)
# why cheap -> China
scratch(T["tapi1"] - 0.05, 0.75); put(pop(), T["kenapa"], 0.6)
for i in range(3): put(pop(), T["murah"] - 0.2 + i * 0.12, 0.6)
put(whoosh(1.6), T["katchina"] - 0.45, 0.9); put(impact(.4), T["katchina"] + 0.25, 0.5)
for i in range(18): put(tick(), T["katchina"] + 0.1 + i * 0.04, 0.6)
put(pop(), T["kilang"] - 0.2, 0.6); engine(T["kapasiti"] - 0.1, 1.4, 0.4); zap(T["kapasiti"] + 0.5, 0.4)
boom(T["perang"] - 0.05, 0.8); glass(T["perang"], 0.4)
put(whoosh(1.6), T["jadi1"] - 0.1, 0.6); engine(T["banjir"] - 0.1, 2.2, 0.35)
for i in range(5): put(ping(700 + 120 * i), T["jadi1"] + 1.4 + i * 0.18, 0.3)
# Thailand
put(whoosh(1.2), T["thai1"] - 0.2, 0.7); put(pop(), T["thai1"] + 0.4, 0.6)
for i in range(14): put(tick(), T["sapu"] + 1.0 * (1 - (1 - i / 14) ** 2), 1)
put(impact(.5), T["pertiga"], 0.7); put(impact(.4), T["goyah"] - 0.1, 0.6); scratch(T["goyah"], 0.35)
# Malaysia + plot twist
put(whoosh(1.2), T["malaysia2"] - 0.3, 0.8); engine(T["malaysia2"], 1.4, 0.45); put(impact(.5), T["pecut"] - 0.1, 0.7)
put(whoosh(0.8), T["proton1"] - 0.1, 0.5); put(whoosh(0.8), T["perodua"] - 0.1, 0.5)
zap(T["plot"] - 0.15, 0.7); boom(T["plot"] - 0.1, 0.6)
put(pop(), T["proton2"] - 0.15, 0.7)
for i in range(12): put(tick(), T["separuh"] - 0.2 + 0.9 * (1 - (1 - i / 12) ** 2), 1)
boom(T["geely2"] - 0.1, 0.7)
# time bomb
boom(T["bom1"] - 0.05, 0.8)
for k in range(int(T["jadi2"] - T["tapi2"]) + 1): put(tone(1500, .05, .001, .04) * .35, T["tapi2"] + k, 0.9)
put(whoosh(0.9), T["nilai"] - 0.2, 0.4); n_ = int(1.0 * SR); tt_ = np.arange(n_) / SR; put(np.sin(2 * np.pi * (900 * np.exp(-tt_ * 1.6) + 120) * tt_) * env(n_, .01, .5) * .4, T["jatuh"] - 0.3, 0.6)
put(pop(), T["alat"] - 0.1, 0.7)
put(whoosh(1.2), T["thai2"] - 0.25, 0.7); put(pop(), T["thai2"] - 0.1, 0.6)
put(impact(.5), T["muflis"] - 0.1, 0.8); put(pop(), T["ribuan"] - 0.1, 0.6)
put(impact(.5), T["servis"] - 0.05, 0.85); put(impact(.5), T["waranti"] - 0.05, 0.85); glass(T["waranti"], 0.35)
# halves: bomb goes off
put(whoosh(1.0), T["jadi2"] - 0.1, 0.6); put(ping(1320), T["penyelamat"], 0.4)
boom(T["bom2"] - 0.05, 1.0); glass(T["bom2"], 0.5)
# CTA
boom(T["kalau"] - 0.1, 0.5); put(pop(), T["canggih"] - 0.6, 0.9); put(pop(), T["setia"] - 0.3, 0.9)
put(pop(), T["selamat"] - 0.2, 0.6); put(pop(), T["selamat"] + 0.3, 0.6)
put(ping(990), T["buktikan"], 0.5); put(whoosh(1.0), T["end_vo"] + 0.3, 0.4); put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
