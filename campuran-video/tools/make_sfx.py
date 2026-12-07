#!/usr/bin/env python3
"""Sound bed for campuran-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# hook: fly-in, title slam, crack
put(whoosh(1.8), 0.0, 0.4); boom(T["tamat"], 0.8); put(lp(noise(.3), 4000) * env(int(.3 * SR), .001, .25), T["tamat"], 0.7)
put(pop(), T["matang"] - 0.5, 0.9); put(pop(), T["lambat"] - 0.5, 0.9)
# 61 years
put(whoosh(1.2), T["ikut"], 0.35); put(impact(.5), T["ikut"] + 0.55, 0.5)
for i in range(16): put(tick(), T["n61"] - 0.2 + 1.3 * (1 - (1 - i / 16) ** 2), 1)
for k in ("stabil", "dasar"): put(ping(990), T[k] - 0.3, 0.5)
put(tone(220, .4, .002, .35) * .5, T["lemah"] - 0.3, 1)
# PRU14 tumbang
put(impact(.5), T["pru14"] - 0.4 + 0.45, 0.5); put(pop(), T["y2018"] - 0.3, 0.8); put(lp(noise(.6), 5000) * env(int(.6 * SR), .001, .5), T["dominasi"], 0.5); boom(T["tumbang"], 1.0)
# Sheraton: fly in + three PMs
put(whoosh(2.0), T["dua"], 0.5); put(ping(880), T["sheraton"] - 0.3, 0.5)
for k, d in (("sheraton", 0.2), ("n3", -0.1), ("menteri", -0.1)): put(impact(.5), T[k] + d + 0.45, 0.5)
put(pop(), T["penggal"] - 0.4, 0.9)
# PRU15 hung
put(whoosh(1.8), T["kemuncak"], 0.45); put(pop(), T["pru15"] - 0.3, 0.8)
for i in range(30): put(tick(), T["pertama"] - 0.2 + 1.6 * (1 - (1 - i / 30) ** 2), 0.8)
boom(T["tergantung"], 0.9); put(ping(660), T["n112"], 0.6)
# unity government
put(whoosh(1.2), T["akhirnya"], 0.35); put(impact(.4), T["musuh"], 0.5)
for k in ("ph", "bn", "gps", "grs"): put(pop(), T[k] - 0.15, 0.8)
put(tone(523, .5, .01, .4) * .3 + tone(659, .5, .01, .4) * .25, T["bergabung"], 1); put(impact(.5), T["bentuk"] + 0.05, 0.5); put(ping(1320), T["bentuk"] + 0.3, 0.4)
# PN
put(whoosh(1.4), T["manakala"], 0.4); put(impact(.5), T["pas"] + 0.15, 0.5); put(impact(.5), T["bersatu"] + 0.15, 0.5); put(pop(), T["pn"] - 0.2, 0.9); put(ping(880), T["pembangkang2"] - 0.6, 0.4)
# scale
put(whoosh(1.4), T["tapi2"] + 0.3, 0.35); put(tone(180, .5, .01, .4) * .5, T["semak"], 1); put(tone(150, .5, .01, .4) * .5, T["main"], 1)
put(pop(), T["takut"] - 0.2, 0.9); boom(T["merajuk"] - 0.1, 0.6)
# ending
put(whoosh(1.4), T["korang"], 0.35); put(pop(), T["gabungan2"] - 0.4, 0.9); put(pop(), T["campuran"] - 0.5, 0.9); put(ping(990), T["cuba"], 0.5)
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
