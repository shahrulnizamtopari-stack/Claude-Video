#!/usr/bin/env python3
"""Sound bed for sabah-siaga-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
assets/story.js (VO time), so run tools/build_story.py first."""
import os, re, json, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = open(os.path.join(ROOT, "assets", "story.js")).read()
T = json.loads(re.search(r"export const T = (\{.*?\});", js).group(1))
DUR = float(re.search(r"DURATION = ([\d.]+)", js).group(1))
SR = 48000; N = int(SR * DUR); out = np.zeros(N); rng = np.random.default_rng(3)

def lp(x, fc):  # one-pole low pass
    from scipy.signal import lfilter
    a = 1 - np.exp(-2 * np.pi * fc / SR); return lfilter([a], [1, a - 1], x)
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
def ticks(t, d=0.7, k=14):
    for i in range(k): put(tick(), t + d * (1 - (1 - i / k) ** 2), 1)
def clang(t, g=0.5):  # metal bars
    put(sum(tone(f, .7, .001, .68) / (i + 1) for i, f in enumerate([410, 873, 1307, 2110])), t, g * 0.5); put(impact(.4), t, g)
# hook
boom(0.02, 0.6); put(whoosh(1.4), 0.1, 0.4); put(impact(.4), T["betul"] - 0.1, 0.5); boom(T["tipu"], 1.0); boom(T["separuh"], 0.8)
# 8 Dec: clock, fly-in, boat, head count
put(whoosh(1.6), T["pukul"], 0.4); ticks(T["d8"] + 0.6, 1.6, 20); put(ping(880), T["bot"] - 0.1, 0.45); put(ping(1320), T["tanjung"] - 0.1, 0.45)
for i in range(7): put(pop(), T["tujuh"] - 0.1 + i * 0.09, 0.7)
# seized items
put(whoosh(.7), T["pukat"] - 0.1, 0.35)
for k in ["raifal", "grenad", "pistol", "jaket"]: put(impact(.5), T[k] - (0.35 if k == "jaket" else 0.05), 0.65)
# two officers
put(whoosh(1.0), T["lagi"], 0.35); put(pop(), T["polis"] - 0.15, 0.9); put(pop(), T["polis"] - 0.03, 0.9); put(whoosh(1.2), T["mereka"] - 0.8, 0.3); put(pop(), T["mereka"] - 0.1, 0.8); put(pop(), T["gabenor"] - 0.1, 0.8)
# court
put(whoosh(1.2), T["d17"] - 0.1, 0.4); ticks(T["n15"] - 0.2); clang(T["penjara"] - 0.02, 0.8); put(impact(.6), T["seorang"] - 0.05, 0.7)
# Manila
put(impact(.6), T["ingat"], 0.5); put(whoosh(2.0), T["habis"] + 0.4, 0.5); put(ping(880), T["filipina"] - 0.4, 0.4); put(pop(), T["filipina"] + 0.2, 0.7); put(whoosh(1.0), T["pernah"] - 0.1, 0.2); boom(T["tuntutan"], 0.7); put(pop(), T["guna"] - 0.7, 0.8)
# reply
put(whoosh(1.4), T["wisma"] - 0.3, 0.45); put(pop(), T["wisma"] + 0.3, 0.7); boom(T["berasas"] - 0.03, 0.9)
# checklist + radar
put(whoosh(1.0), T["jadi"], 0.3)
for k in ["bersedia", "ketat"]: put(ping(1180), T[k] - 0.05, 0.5)
put(tone(220, .5, .01, .4) + .5 * tone(233, .5, .01, .4), T["dihantar"] - 0.05, 0.45); put(ping(780), T["minta"] - 0.05, 0.5)
tt0 = T["anggota"]
while tt0 < T["jadi2"] - 0.5: put(ping(1560), tt0, 0.12); tt0 += 3.3
# verdict + poll
put(impact(.5), T["perang"] - 0.4, 0.6); put(impact(.5), T["tapi3"] + 0.3, 0.6); boom(T["cuma"], 0.6); put(ping(1320), T["cuma"], 0.5)
put(pop(), T["patut"] - 0.1, 0.9); put(pop(), T["tambah"], 0.9); put(ping(990), T["komen"] - 0.1, 0.5)
put(pop(), T["end_vo"] + 1.4, 1); put(pop(), T["end_vo"] + 1.9, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
