#!/usr/bin/env python3
"""Sound bed for netanyahu-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
assets/story.js, so run tools/build_story.py first."""
import os, re, json, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = open(os.path.join(ROOT, "assets", "story.js")).read()
T = json.loads(re.search(r"export const T = (\{.*?\});", js).group(1))
DUR = float(re.search(r"DURATION = ([\d.]+)", js).group(1))
SR = 48000; N = int(SR * DUR); out = np.zeros(N); rng = np.random.default_rng(7)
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
    s = noise(d); tt = np.linspace(0, 1, len(s)); return lp(s, 1800) * np.sin(np.pi * tt) ** 2 * 0.9
def impact(d=.6):
    s = lp(noise(d), 900) * env(int(d * SR), .002, d * .9); n2 = int(d * SR); tt2 = np.arange(n2) / SR
    return s * 1.1 + np.sin(2 * np.pi * (70 * np.exp(-tt2 * 4) + 42) * tt2) * env(n2, .002, d * .85)
def ping(f=880):
    a = tone(f, .5, .002, .45); b = tone(f * 2.01, .3, .002, .28); a[:len(b)] += .4 * b; return a * 0.4
def pop():
    d = .09; n2 = int(d * SR); tt2 = np.arange(n2) / SR
    return np.sin(2 * np.pi * (520 * np.exp(-tt2 * 30) + 180) * tt2) * env(n2, .001, .08) * .6
def tick(): return tone(2400, .025, .001, .02) * .25
def boom(t, g=0.9):
    n = int(1.2 * SR); tt = np.arange(n) / SR
    put(np.sin(2 * np.pi * (110 * np.exp(-tt * 3) + 38) * tt) * np.exp(-tt * 2.4), t, g); put(impact(.8), t, g * 0.8)
def stampS(t, g=0.8): put(impact(.35), t, g); put(lp(noise(.12), 2500) * env(int(.12 * SR), .001, .1), t, g * 0.6)

tt = np.arange(N) / SR
drone = sum(np.sin(2 * np.pi * f * tt + k) / k for k, f in enumerate([55, 110, 165, 220], 1))
put(drone * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 9)) * env(N, 2.0, 2.5) * 0.035, 0, 1)
# hook
put(whoosh(1.6), 0.0, 0.4); put(impact(.6), 0.05, 0.6); put(impact(.5), 0.5, 0.5)  # title + figure lands
boom(T["jatuh"] - 0.1, 1.0); stampS(T["jatuh"] + 0.3); put(pop(), T["tapi1"] - 0.1, 0.7)
# to the Knesset
put(whoosh(2.0), T["tengok"] + 0.5, 0.45); put(ping(880), T["parlimen"] - 0.3, 0.4); put(pop(), T["parlimen"] - 0.2, 0.7)
for i in range(14): put(tick(), T["n58"] - 0.2 + 0.8 * (1 - (1 - i / 14) ** 2), 1)
for i in range(12): put(tick() * 0.9, T["n50"] - 0.2 + 0.8 * (1 - (1 - i / 12) ** 2), 1)
put(impact(.5), T["n50"] + 0.6, 0.45)
# Eisenkot
put(impact(.5), T["gadi"] + 0.05, 0.55); put(pop(), T["gadi"], 0.7); put(lp(noise(.5), 3000) * env(int(.5 * SR), .05, .3) * .5, T["perdana1"] + 0.2, 1)
put(whoosh(0.8), T["siapa"] - 0.2, 0.3); put(pop(), T["bekas"] - 0.2, 0.8)
# Dahiya
put(whoosh(2.0), T["orang"] - 0.1, 0.45); put(ping(660), T["dahiya"] - 0.3, 0.5); put(pop(), T["doktrin"] - 0.1, 0.7); boom(T["kekuatan"], 0.9)
# Lieberman
put(whoosh(1.6), T["menteri2"] - 0.2, 0.4); put(impact(.5), T["menteri2"] + 0.25, 0.5); put(impact(.5), T["lieberman"] - 0.05, 0.55); put(pop(), T["antara"] - 0.1, 0.8)
# Gaza promises
put(whoosh(1.8), T["janji1"] - 0.2, 0.4); put(ping(990), T["gaza"] - 0.2, 0.35); put(pop(), T["janji1"], 0.7)
put(ping(1320), T["hapuskan"] - 0.1, 0.45); put(tone(220, .35, .002, .3) * .6, T["tak"] - 0.1, 1); stampS(T["palestin1"] + 0.25, 0.9); boom(T["palestin1"] + 0.3, 0.6)
# ICC
put(whoosh(2.4), T["netanyahu2"] - 0.1, 0.5); put(impact(.5), T["netanyahu2"] + 0.55, 0.5); put(ping(880), T["waran"] - 0.6, 0.4); put(pop(), T["waran"] - 0.1, 0.8)
put(impact(.5), T["aktif"], 0.6); put(pop(), T["penganalisis"], 0.7); put(pop(), T["terdedah"], 0.6); stampS(T["tiada"], 0.8)
# ending
put(whoosh(2.2), T["jadi"] - 0.1, 0.45); put(impact(.45), T["jadi"] + 0.35, 0.45); put(impact(.45), T["jadi"] + 0.75, 0.45)
put(pop(), T["komen"] - 0.2, 0.8); put(ping(990), T["komen"], 0.5); put(pop(), T["heret"] - 0.2, 0.9); put(pop(), T["atau"] - 0.1, 0.9)
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)
pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
