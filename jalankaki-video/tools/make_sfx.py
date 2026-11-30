#!/usr/bin/env python3
"""Sound bed for jalankaki-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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

# scene cuts: glitch burst (as SC in index.html)
cuts = [T["kejohanan"] - 0.2, T["n50"] - 0.3, T["dalam"] - 0.2, T["tapi2"] - 0.2, T["bapanya"] - 0.2, T["video"] - 0.2, T["ingat"] - 0.3, T["pada"] - 0.2]
for c in cuts:
    n = int(.14 * SR); gl = noise(.14) * (np.sign(np.sin(2 * np.pi * 60 * np.arange(n) / SR)) * .5 + .5) * env(n, .002, .1)
    put(gl * .5, c - 0.05, 0.5)
# map flights
put(whoosh(1.6), T["kejohanan"] - 0.2, 0.45); put(whoosh(1.4), T["video"] - 0.2, 0.4)
# hook
put(impact(.4), T["ni"], 0.5); put(impact(.8), T["lari"] - 0.05, 0.95)
n = int(.4 * SR); put(np.sin(2 * np.pi * 880 * np.arange(n) / SR) * env(n, .01, .3) * .3, T["oren1"] - 0.3, 1)
put(pop(), T["oren1"], 0.8)
# map 1
put(ping(660), T["stadium"], 0.5); put(impact(.4), T["acara"] - 0.1, 0.5)
for i in range(3): put(tick() * 2, T["n14"] - 0.1 + i * 0.35, 1)
# pintas
put(pop(), T["peserta1"], 0.8); put(pop(), T["wafiyya1"], 0.8); put(whoosh(.7), T["potong"] - 0.1, 0.6)
put(impact(.8), T["berlari"], 0.95)
# rule: footsteps of the walker (every half swing), runner bounce
ph0 = T["dalam"] - 0.1
t = ph0
while t < T["tapi2"] - 0.3:
    put(tone(140, .05, .001, .04) * .5, t, 1); t += np.pi / 5.5
put(impact(.4), T["kaki2"] - 0.1, 0.5); put(ping(990), T["sentuh"], 0.45); put(ping(990), T["lurus"] - 0.2, 0.4)
put(impact(.6), T["batalkan"] - 0.2, 0.7)
# result rows
for k in (T["tapi2"] - 0.05, T["dikatakan"] - 0.1, T["tapi2"] + 0.3, T["wafiyya2"] - 0.1): put(pop(), k, 0.8)
# protest stamp
put(pop(), T["bapanya"] - 0.05, 0.7); put(impact(.9), T["ditolak"] - 0.1, 1.0)
# views count-up ticks, pin, caricature drop, quote
for i in range(14): put(tick(), T["video"] + (T["juta"] - T["video"] + 0.2) * (1 - (1 - i / 14) ** 2), 1)
put(ping(660), T["menteri"], 0.5); put(impact(.5), T["taufiq"] + 0.15, 0.7); put(pop(), T["katanya"] - 0.1, 0.8)
# who
put(impact(.4), T["ingat"] - 0.2, 0.5); put(whoosh(.4), T["bukan_budak"], 0.5); put(impact(.6), T["yang_kena"] - 0.1, 0.8)
for k in (T["hakim2"] - 0.2, T["hakim2"] + 0.3, T["penganjur2"] - 0.1): put(pop(), k, 0.8)
# close
put(impact(.4), T["disemak"] - 0.1, 0.5); put(pop(), T["disemak"], 0.8); put(pop(), T["disemak"] + 0.15, 0.8)
for i in range(3): put(pop(), T["komen"] - 0.5 + i * 0.35, 0.8)
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
