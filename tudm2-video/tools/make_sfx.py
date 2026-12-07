#!/usr/bin/env python3
"""Sound bed for tudm2-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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

# camera flights (as K in index.html)
for t in (0.0, T["ingat"] - 0.3, T["dari"] - 0.1, T["bekalan"], T["tiga"], T["politik3"], T["setakat"], T["panglima"]):
    put(whoosh(1.4), t, 0.35)
# zoom punches (as ZP)
for k in ("politik1", "lari1", "k96", "k21", "penerbangan", "tawau", "indonesia", "segi", "lima1", "tiga", "politik2", "suami",
          "lari2", "belum", "k26", "lapan", "sprm", "buang", "berbaloi"):
    put(whoosh(.55), T[k] - 0.2, 0.3)
# hook: title slam, stamp
put(impact(.8), T["ahli1"], 0.9); put(impact(.7), T["lari1"], 0.85)
# pins
for k in ("subang", "labuan", "tawau", "segi"): put(ping(660), T[k] + 0.05, 0.45)
for k in ("indonesia", "filipina"): put(ping(880), T[k], 0.45)
# photo window
put(whoosh(.7), T["ketua"] - 0.6, 0.45); put(impact(.4), T["ketua"] - 0.25, 0.35)
# flights: rising engine-ish swell along each arc
for a, b in ((T["dari"] + 0.2, T["labuan"] + 0.3), (T["labuan"], T["tawau"] + 0.5)):
    n = int((b - a) * SR); tt = np.arange(n) / SR
    put(lp(noise(b - a), 700) * env(n, (b - a) * .5, (b - a) * .4) * .8 + np.sin(2 * np.pi * (180 + 120 * tt / (b - a)) * tt) * env(n, .2, .3) * .15, a, 0.5)
# count-ups
for a, d, n in ((T["k96"] - 0.1, 0.9, 12), (T["k21"] - 0.3, 0.9, 12), (T["lima1"] - 0.1, 0.8, 12), (T["k26"] - 0.25, 0.9, 14)):
    for i in range(n): put(tick(), a + d * (1 - (1 - i / n) ** 2), 1)
# cards in
for t in (T["k96"] - 0.2, T["aktif"] - 0.15, T["k21"] + 0.3, T["labuan"] - 0.1, T["upah"] - 0.15, T["sprm"] - 0.2, T["panglima"] - 0.05, T["lima2"] - 0.15):
    put(pop(), t, 0.8)
# silhouettes
for t in (T["politik2"] - 0.2, T["suami"] - 0.15, T["isteri"] - 0.15): put(pop(), t, 0.9)
put(ping(1100), T["penyelaras"], 0.35)
# radar sweep pings
for i in range(8): put(ping(520), T["lari2"] - 0.2 + i * 0.45 / 0.55 * 0.55 * 1.8, 0.25)
put(impact(.6), T["lari2"], 0.6)
# stamp
put(impact(.8), T["belum"], 0.95)
# 26 people icons
for i in range(26): put(pop() * .6, T["k26"] - 0.25 + i * 0.035, 0.5)
put(impact(.45), T["lapan"], 0.55)
put(impact(.5), T["buang"], 0.6)
# comments
put(pop(), T["komen"] - 0.1, 1); put(pop(), T["komen"] + 0.25, 1)
# outro clicks
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
