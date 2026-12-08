#!/usr/bin/env python3
"""Sound bed for sarawak-bi-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# hook: fly-in to Borneo, flag fill, letter, + ENGLISH
put(whoosh(1.8), 0.0, 0.45); put(ping(880), 0.9, 0.35); drop(0.6); put(pop(), T["inggeris1"] - 0.15, 0.9); paper(T["inggeris1"] + 0.15, 0.35)
# UEC: pull out, certificate, Putrajaya x / Sarawak tick, BIJAK / LARI
put(whoosh(1.6), T["sijil"] - 0.3, 0.45); drop(T["sijil"] + 0.05); put(pop(), T["putrajaya"] - 0.2, 0.7)
put(impact(.4), T["iktiraf"] - 0.1, 0.5); put(tone(220, .3, .003, .25) * .5, T["iktiraf"] - 0.1, 1); put(ping(1320), T["sejak"] - 0.2, 0.45); put(pop(), T["y2015a"], 0.8)
boom(T["bijak"] - 0.1, 0.6); put(pop(), T["atau1"] - 0.1, 0.6); boom(T["lari"] - 0.1, 1.0)
# 2015 Adenan, accusations
put(whoosh(2.0), T["tahun2015"] - 0.4, 0.45); put(impact(.5), T["tahun2015"] - 0.1, 0.55); drop(T["adenan"] - 0.05); put(pop(), T["rasmi2"] - 0.3, 0.7)
put(impact(.6), T["dituduh"] - 0.15, 0.7); put(pop(), T["dituduh"] - 0.1, 0.8); put(pop(), T["tolak"] - 0.1, 0.8)
# Constitution, shield, DUN photo, SAH
drop(T["tapi1"] + 0.05); put(ping(990), T["perkara"] - 0.1, 0.45); paper(T["selagi"], 0.45); drop(T["dun"] - 0.15); boom(T["disekat"] - 0.05, 0.6)
# UEC -> universities, PERCUMA
put(whoosh(1.6), T["tahun_ni"] - 0.2, 0.4)
for k2, key in enumerate(["uec2", "univ1", "percuma"]): put(pop(), T[key] - 0.1, 0.8)
for i in range(3): put(ping(990 + 220 * i), T["univ1"] - 0.1 + 0.15 * i, 0.3)
put(pop(), T["milik"] - 0.2, 0.6); boom(T["percuma"] - 0.05, 0.8); put(tone(3200, .35, .001, .3) * .3, T["percuma"], 1)
# critics: red, news chip, Abang Johari, bubbles, TAK PATRIOTIK
put(lp(noise(1.2), 600) * env(int(1.2 * SR), .3, .6) * .6, T["pengkritik"] - 0.3, 1); put(pop(), T["pengkritik"] - 0.2, 0.7); paper(T["jejas"], 0.45)
drop(T["pemimpin"] - 0.15)
for key in ["perpaduan", "pemimpin", "dilabel"]: put(pop(), T[key] - 0.15, 0.75)
boom(T["patriotik"] - 0.05, 1.0)
# cabinet twist
put(whoosh(2.0), T["tapi2"] - 0.2, 0.45); put(ping(880), T["mei"] - 0.2, 0.4); drop(T["kabinet"] - 0.05); put(lp(noise(1.4), 2500) * env(int(1.4 * SR), .1, .5) * .35, T["kabinet"] + 0.1, 1)
put(pop(), T["setuju"] - 0.1, 0.8); put(pop(), T["laluan"] - 0.2, 0.7); paper(T["univ2"], 0.4); put(pop(), T["syarat"] - 0.3, 0.7)
put(ping(1320), T["bm2"] - 0.1, 0.5); put(ping(1760), T["sejarah"] - 0.1, 0.5)
# BM required to graduate
put(whoosh(2.0), T["dan_sw"] - 0.3, 0.45); drop(T["dan_sw"] + 0.05); put(ping(1320), T["bm3"] - 0.1, 0.45); boom(T["wajib"] - 0.05, 0.7); put(whoosh(.9), T["graduat"] - 0.1, 0.35)
# ending: two roads, poll, comments
put(whoosh(2.0), T["pilih"] - 0.4, 0.45); put(pop(), T["persoalan"] - 0.1, 0.7)
put(lp(noise(1.0), 2500) * env(int(1.0 * SR), .1, .4) * .4, T["ikut"] - 0.4, 1); put(pop(), T["ikut"] - 0.2, 0.9)
put(lp(noise(1.0), 2500) * env(int(1.0 * SR), .1, .4) * .4, T["patuh"] - 0.4, 1); put(pop(), T["patuh"] - 0.2, 0.9)
put(pop(), T["patuh"] + 0.3, 0.7); put(pop(), T["komen"] + 0.2, 0.7); put(ping(990), T["komen"] - 0.3, 0.4)
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
