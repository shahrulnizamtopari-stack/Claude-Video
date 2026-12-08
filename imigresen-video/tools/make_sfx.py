#!/usr/bin/env python3
"""Sound bed for imigresen-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# hook: globe fly-in, flag, Borneo glow, gate line, locks
put(whoosh(1.6), 0.0, 0.4); put(ping(880), 0.5, 0.35); put(ping(660), T["dua"], 0.45); put(whoosh(1.0), 2.0, 0.25); put(impact(.4), 2.4, 0.35)
boom(T["masuk1"] - 0.05, 0.8); put(pop(), T["masuk1"] - 0.5, 0.7); put(pop(), T["masuk1"] - 0.35, 0.7)
# flights + counter
put(whoosh(2.2), T["orang"], 0.35); put(ping(990), T["orang"], 0.35); put(ping(1320), T["sarawak1"] - 0.2, 0.35); put(ping(1320), T["sabah1"] - 0.2, 0.35)
put(whoosh(1.0), T["kaunter"] - 0.7, 0.35); put(impact(.4), T["kaunter"] - 0.15, 0.45); put(whoosh(.8), T["tunjuk"] - 0.5, 0.25)
put(pop(), T["ic"], 0.8)
for i in range(6): put(tick(), T["ic"] + 0.3 + i * 0.08, 1)
put(pop(), T["pas1"] - 0.2, 0.8); put(impact(.5), T["macam"] - 0.05, 0.6); boom(T["macam"] + 0.5, 0.6)
# MA63
put(whoosh(1.2), T["ni_bukan"] - 0.2, 0.3); put(whoosh(1.0), T["kuasa1"] - 0.6, 0.35); put(impact(.5), T["kuasa1"] - 0.1, 0.5)
put(whoosh(.9), T["perjanjian"] - 0.6, 0.3); put(ping(1320), T["y1963"], 0.45); put(pop(), T["n20"] - 0.2, 0.8); put(pop(), T["n18"] - 0.2, 0.8)
put(lp(noise(.6), 3000) * env(int(.6 * SR), .05, .3) * .5, T["syarat2"] - 0.1, 1); put(ping(990), T["sebelum"], 0.35)
# Sarawak ban
put(whoosh(2.0), T["dan_kuasa"], 0.4); put(ping(880), T["dan_kuasa"] + 0.6, 0.35); put(pop(), T["kertas"] - 0.3, 0.8); boom(T["halang"], 0.7)
for i in range(32): put(tick(), T["halang"] + i * 0.06, 1)
put(ping(1320), T["n30"] + 0.3, 0.4); put(impact(.6), T["aktivis"] + 1.2, 0.7)
# 90 days, permit, free
put(whoosh(1.6), T["yang_ramai"], 0.35); put(pop(), T["pas2"] - 0.3, 0.8)
for i in range(14): put(tick(), T["n90"] - 0.6 + 0.9 * (1 - (1 - i / 14) ** 2), 1)
put(whoosh(1.0), T["nak"] - 0.3, 0.3); put(impact(.6), T["permit"] - 0.2, 0.7); put(pop(), T["permit"] - 0.1, 0.6)
put(whoosh(1.6), T["tapi_orang"], 0.35); put(ping(1320), T["bila"] - 0.3, 0.5); put(ping(1760), T["bila"] - 0.1, 0.35)
# tourist photo
put(whoosh(1.0), T["bagi1"] - 0.5, 0.4); put(impact(.5), T["bagi1"] - 0.2, 0.5); put(pop(), T["pelancong"] - 0.5, 0.9)
# Borneo shield
put(whoosh(2.0), T["tapi_cuba"], 0.4); put(lp(noise(1.4), 1200) * env(int(1.4 * SR), .4, .6) * .5, T["bagi2"], 1); boom(T["benteng"] - 0.1, 0.7)
put(pop(), T["tanah"] - 0.25, 0.8); put(pop(), T["identiti"] - 0.25, 0.8); put(pop(), T["peluang"] - 0.25, 0.8)
# AKPS news
put(whoosh(2.0), T["sebab1"], 0.4); put(ping(990), T["sebab1"] + 0.6, 0.35); put(pop(), T["tangguhkan"] - 0.4, 0.8)
put(lp(noise(.9), 3000) * env(int(.9 * SR), .05, .4) * .5, T["risau"] - 0.2, 1); boom(T["terhakis"] - 0.1, 0.8)
# ending poll + comments
put(whoosh(1.6), T["jadi"], 0.35); put(pop(), T["kekal"] - 0.3, 0.9); put(pop(), T["buka"] - 0.3, 0.9); put(ping(990), T["mana"], 0.4)
for i in range(3): put(pop(), T["orang_sabah"] - 0.2 + i * 0.45, 0.7)
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
