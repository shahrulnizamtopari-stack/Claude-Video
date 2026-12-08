#!/usr/bin/env python3
"""Sound bed for royalti-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# hook: Borneo lights up, rigs ping, 5% slam
put(whoosh(1.6), 0.0, 0.4); put(ping(660), 0.8, 0.35); put(ping(880), 1.1, 0.35); put(whoosh(1.0), T["minyak"] - 0.5, 0.3); put(pop(), T["minyak"] - 0.3, 0.8)
for i, d in enumerate([0, .15, .3, .45]): put(ping(1320 + 220 * i), T["minyak"] + d, 0.18)
boom(T["p5"] - 0.05, 1.0)
# 1974: doc drop, stamp, donut
put(whoosh(1.0), T["sejak"] + 0.1, 0.35); put(impact(.5), T["sejak"] + 0.6, 0.5); put(impact(.6), T["y1974"] - 0.05, 0.7)
put(pop(), T["y1974"] + 0.4, 0.8); put(tone(1800, .08, .002, .07) * .3, T["y1974"] + 1.0, 1)
# gold flow to KL
put(whoosh(1.8), T["borneo"] - 0.2, 0.4)
for i in range(3): put(ping(990 + 165 * i), T["borneo"] + 1.4 + i * 0.3, 0.3)
put(whoosh(1.0), T["lebuh"] - 0.4, 0.3); put(pop(), T["lebuh"] - 0.3, 0.8); put(ping(1320), T["menara"], 0.35)
# kontras
put(whoosh(1.2), T["tapi2"] - 0.2, 0.35); put(whoosh(.9), T["kawasan"] - 0.6, 0.3); put(impact(.5), T["kawasan"] - 0.5, 0.45)
for k in ["jalan", "air", "elektrik"]: put(pop(), T[k] - 0.15, 0.9); put(impact(.35), T[k] - 0.1, 0.3)
# angin dah berubah
put(whoosh(1.6), T["sekarang"] - 0.3, 0.5); boom(T["angin"] - 0.05, 0.9); put(impact(.5), T["berubah"], 0.5)
n = int(1.0 * SR); tt = np.arange(n) / SR; put(np.sin(2 * np.pi * (300 + 900 * tt) * tt) * env(n, .2, .4) * .25, T["berubah"] + 0.1, 1)
# Sarawak / Petros
put(whoosh(1.4), T["sarawak2"] - 0.4, 0.4); put(pop(), T["kawalan"] - 0.3, 0.8); put(ping(880), T["kawalan"], 0.35)
for i in range(3): put(ping(1100 + 110 * i), T["kawalan"] + 0.9 + i * 0.2, 0.25)
put(impact(.6), T["petros"] - 0.45, 0.6); put(pop(), T["petros"], 0.6)
# Sabah 40%
put(whoosh(1.6), T["manakala"] - 0.1, 0.4); put(pop(), T["sabah3"] + 0.4, 0.8)
for i in range(14): put(tick(), T["p40"] - 0.35 + 0.8 * (1 - (1 - i / 14) ** 2), 1)
boom(T["p40"] + 0.45, 0.6); put(pop(), T["bersih"] - 0.1, 0.8); put(whoosh(.6), T["ma63"] - 0.2, 0.25)
# hak, bukan tamak
put(whoosh(1.3), T["bagi"] - 0.4, 0.4)
for i in range(3): put(ping(880 + 220 * i), T["bagi"] + i * 0.55, 0.35)
boom(T["tamak"] - 0.05, 0.9); put(pop(), T["ambil"] - 0.2, 0.6); put(impact(.4), T["tertangguh"], 0.4)
# sudut lain
put(whoosh(1.8), T["cuma2"] - 0.2, 0.45); put(pop(), T["petronas"] - 0.4, 0.8)
for i in range(12): put(tick(), T["petronas"] - 0.2 + 0.8 * (1 - (1 - i / 12) ** 2), 1)
n = int(0.8 * SR); tt = np.arange(n) / SR; put(np.sin(2 * np.pi * (700 - 450 * tt) * tt) * env(n, .01, .3) * .35, T["mengecil"], 1)
put(whoosh(1.2), T["dana"] - 0.3, 0.3); put(impact(.6), T["terkesan"], 0.6)
# ending
put(whoosh(1.0), T["jadi"] - 0.2, 0.35); put(impact(.4), T["pihak"], 0.4); put(pop(), T["kawal"] - 0.5, 0.9); put(pop(), T["kekalkan"] - 0.3, 0.9); put(ping(990), T["cuba"], 0.45)
put(whoosh(1.0), T["end_vo"] + 0.3, 0.35); put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)



pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
