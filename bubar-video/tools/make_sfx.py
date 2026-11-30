#!/usr/bin/env python3
"""Sound bed for shuhaily-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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

# bed: drone + pulse; silent in the re-hook
n = N; tt = np.arange(n) / SR
drone = sum(np.sin(2 * np.pi * f * tt + k) / k for k, f in enumerate([55, 110, 165, 220], 1))
lvl = np.full(n, 0.04)
lvl *= 1 - 0.95 * np.clip(1 - np.abs(tt - (T["tunggu"] + 1.2)) / 1.8, 0, 1)
lvl *= np.clip((T["adil"] - 0.5 - tt) / 1.0, 0, 1) * 0.5 + 0.5
put(drone * lvl, 0, 1)
for t in (T["insiden"] - 0.4, T["datuk"] - 0.3, T["tempoh"] - 0.3, T["tunggu"] + 0.3, T["sedangkan"] - 0.3, T["adil"] - 0.3):
    put(whoosh(.9), t, 0.35)
for i in range(29): put(tick(), 0.1 + i * (T["n29"] + 0.2) / 29, 1)
put(impact(.6), T["n29"] + 0.2, 0.7); put(pop(), 0.5, 0.5)
for a in (T["ketua1"], T["jsj"], T["akps1"]): put(pop(), a - 0.15, 0.6)
put(ping(700), T["sempadan"] - 0.3, 0.4)
put(impact(.8), T["insiden"] - 0.05, 0.9); put(pop(), T["insiden"] + 0.7, 0.6); put(pop(), T["klia"] + 0.3, 0.5)
pap = lp(noise(.5), 5000) * env(int(.5 * SR), .02, .3); put(pap, T["didakwa"] - 0.2, 0.5)
put(ping(880), T["mengaku"] - 0.05, 0.5); put(pop(), T["belum"] - 0.1, 0.6)
put(whoosh(.5), T["ditamatkan"] - 0.2, 0.5); put(impact(.8), T["ditamatkan"] - 0.05, 0.9)
put(impact(1.1), T["tunggu"], 1.1); put(pop(), T["sebuah"] - 0.2, 0.6); put(pop(), T["meja"] - 0.2, 0.6)
put(impact(.5), T["sekretariat"] + 0.29, 0.6)
frost = lp(noise(1.2), 3000) * env(int(1.2 * SR), .3, .8); put(frost, T["cold"] - 0.3, 0.6); put(impact(.6), T["cold"] - 0.1, 0.7)
put(ping(523), T["sedangkan"], 0.4); put(ping(659), T["tidak2"] - 0.3, 0.4)
put(pop(), T["dipinggirkan"] - 0.2, 0.8); put(pop(), T["dipinggirkan"], 0.8); put(ping(990), T["komen"], 0.6)

pk = np.max(np.abs(out)); out = np.tanh(out / pk * 2.4); out = out / np.max(np.abs(out)) * 0.9  # soft-clip so ticks/whooshes are not buried under the big hits
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
