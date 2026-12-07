#!/usr/bin/env python3
"""Sound bed for spm-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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

def clank(d=.7):  # metal bars
    n2 = int(d * SR); tt2 = np.arange(n2) / SR
    s = sum(np.sin(2 * np.pi * f * tt2) * np.exp(-tt2 * k) for f, k in ((310, 7), (587, 9), (1130, 12), (1720, 16)))
    return (s * .35 + lp(noise(d), 3000) * np.exp(-tt2 * 30) * .6) * env(n2, .001, d * .5)
def knock(d=.5):  # gavel on wood
    n2 = int(d * SR); tt2 = np.arange(n2) / SR
    body = np.sin(2 * np.pi * (180 * np.exp(-tt2 * 12) + 90) * tt2) * np.exp(-tt2 * 14)
    return body * 1.2 + lp(noise(d), 2500) * np.exp(-tt2 * 60) * .9
def paper(): return lp(noise(.08), 4000) * env(int(.08 * SR), .002, .07) * .5
def beep(f=1500): return tone(f, .12, .002, .08) * .35

# camera flights (as K in index.html)
for t in (0.0, T["guru"] - 0.6, T["ini"] - 0.4, T["pada2"], T["kau"]):
    put(whoosh(1.4), t, 0.35)
# zoom punches (as ZP)
for k in ("menangis", "ipoh", "p24", "bersalah", "batu", "reman", "d27", "maaf", "k400", "cctv", "cukup"):
    put(whoosh(.55), T[k] - 0.2, 0.28)
# windows popping in (clips + photos)
for t in (T["menangis"] - 0.5, T["ketiga"] - 0.1, T["walaupun"] - 0.15, T["menteri"] - 0.2, 39.55, 42.95):
    put(whoosh(.6), t - 0.3, 0.4); put(pop(), t, 0.8)
# hook: IKAT JAMIN slam, gavel on DITOLAK
put(impact(.6), T["ikat1"], 0.55)
put(knock(.6), T["ditolak"], 1.0); put(impact(.9), T["ditolak"], 0.9)
put(impact(.5), T["menangis"], 0.35)
# pins
for k in ("menangis", "mahkamah3", "batu", "parlimen"): put(ping(660), T[k] + 0.05, 0.45)
# date chip
put(pop(), T["d7"] - 0.15, 0.9); put(impact(.4), T["d7"], 0.35)
# 24 papers drop + counter
a = T["p24"] - 0.25
for i in range(24): put(paper(), a + i * 0.045, 0.8); put(tick(), a + i * 0.045, 0.6)
put(ping(990), T["akta"], 0.35)
put(impact(.5), 0.12, 0.5); put(impact(.6), 0.3, 0.6)
# 7 years: count ticks + bars slam
for i in range(7): put(tick(), T["t7"] - 0.35 + 0.6 * (1 - (1 - i / 7) ** 2), 1)
put(clank(.9), T["penjara1"] + 0.3, 0.9); put(impact(.6), T["penjara1"] + 0.3, 0.5)
# white stamp
put(impact(.8), T["tidak"] - 0.1, 0.9)
# BH card, line to prison, timeline
put(pop(), T["hakim"] - 0.05, 0.8)
n = int(.9 * SR); tt = np.arange(n) / SR
put(np.sin(2 * np.pi * (400 + 300 * tt) * tt) * env(n, .05, .3) * .2, T["dihantar"], 1)
put(pop(), T["sebutan"] - 0.2, 0.7); put(ping(880), T["d27"], 0.5); put(impact(.5), T["reman"], 0.45)
# minister card, 400,000 count
put(pop(), T["menteri"] + 0.1, 0.7)
put(pop(), T["lebih"] - 0.2, 0.8)
for i in range(14): put(tick(), T["k400"] - 0.1 + 0.9 * (1 - (1 - i / 14) ** 2), 1)
put(impact(.5), T["k400"] + 0.8, 0.4)
# vault ticks: biometric beep, time-lock clicks, CCTV beep
put(pop(), T["dinaik"] - 0.2, 0.7)
put(beep(1800), T["biometrik"], 1); put(beep(2400), T["biometrik"] + 0.12, 1)
for i in range(4): put(tick() * 2, T["kunci"] + i * 0.08, 1)
put(beep(1200), T["cctv"], 1); put(impact(.4), T["cctv"], 0.35)
# poll + comment bubbles + KOMEN
put(pop(), T["kau"] - 0.1, 0.8)
put(pop(), T["cukup"] - 0.1, 0.8); put(pop(), T["cukup"] + 0.2, 0.8)
for i in range(3): put(pop(), T["berulang"] - 0.6 + i * 0.35, 0.8)
put(impact(.5), T["komen"] - 0.1, 0.5)
# outro clicks
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
