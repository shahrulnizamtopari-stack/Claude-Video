#!/usr/bin/env python3
"""Sound bed for tudm-update-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
for k in ("ingat", "polis1", "setakat", "tapi1", "d9", "dia", "polis5", "yang2"):
    put(whoosh(1.4), T[k] - 0.4, 0.35)
put(whoosh(1.6), 0.0, 0.3)
# zoom punches (as ZP)
for k in ("tangkap1", "k97", "subang", "s21", "y2024", "s26", "s8", "luar1", "indonesia", "haram", "tarakan", "tawau",
          "terdekat", "diburu", "s10", "kontena", "bersalah", "tangkap2"):
    put(whoosh(.55), T[k] - 0.2, 0.3)
# hook: title slam, wanted stamps, DITAHAN stamp
put(impact(.8), T["tiga"], 0.9)
for i in range(3): put(impact(.35), T["lari1"] + 0.3 + i * 0.15, 0.45)
for i in range(3): put(pop(), T["lari1"] - 0.1 + i * 0.12, 0.7)
put(impact(.8), T["tangkap1"] - 0.05, 0.95)
# pins / map tags
for k in ("subang", "aset2", "politik", "indonesia", "haram", "tarakan", "kalimantan", "tak1", "kontena", "sabah", "sarawak"):
    put(ping(660), T[k] + 0.05, 0.4)
put(impact(.5), T["ditahan2"] - 0.1, 0.6)   # mini photo DITAHAN
# stat count-ups
for k, d in (("k97", .9), ("s21", .8), ("s10", .6)):
    for i in range(12): put(tick(), T[k] - 0.2 + d * (1 - (1 - i / 12) ** 2), 1)
for i in range(21): put(tick() * 1.4, T["kali"] + i * 0.06, 1)
# people icons
for i in range(26): put(pop() * .6, T["s26"] - 0.25 + i * 0.035, 0.5)
put(impact(.5), T["s8"] - 0.15, 0.6)
# suspects cards + stamps
for i in range(3): put(pop(), T["dalangnya"] - 0.2 + i * 0.12, 0.7)
for i in range(3): put(pop(), T["dia"] - 0.2 + i * 0.12, 0.6)
put(impact(.6), T["dia"] - 0.1, 0.7)
for i in range(2): put(impact(.5), T["diburu"] - 0.1 + i * 0.12, 0.7)
# cards in
for k in ("ingat", "polis1", "d9", "dalang", "diserahkan", "dipercayai", "polis5", "kontena"): put(pop(), T[k] - 0.1, 0.8)
# ending: stamp, poll, bubbles, komen
put(impact(.6), T["yang2"], 0.8)
for i in range(2): put(pop(), T["korang"] - 0.2 + i * 0.15, 0.9)
for i in range(3): put(pop(), T["tangkap2"] + i * 0.3, 0.8)
put(ping(990), T["komen"], 0.5)
# red tints
put(impact(.6), T["luar1"], 0.5)
# outro clicks
put(pop(), T["end_vo"] + 1.5, 1); put(pop(), T["end_vo"] + 2.0, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
