#!/usr/bin/env python3
"""Sound bed for beras-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
# hook: globe flies in, flag + title slam, window pops, wipe to the port
put(whoosh(1.8), 0.0, 0.45); boom(0.15, 0.6); put(ping(660), 0.5, 0.4)
put(whoosh(0.8), T["subur"] - 0.35, 0.35); put(pop(), T["subur"] - 0.3, 0.8)
put(whoosh(0.9), T["tapi1"] + 0.05, 0.45); put(impact(.5), T["import"], 0.45); put(pop(), T["berbilion"] - 0.2, 0.7); boom(T["berbilion"], 0.45)
# SSR card: count-up ticks, strike, 54% slam + stamp
put(whoosh(1.6), T["hakikat"] - 0.2, 0.4); put(pop(), T["beras2"] - 0.3, 0.8)
for i in range(16): put(tick(), T["n60"] - 0.2 + 0.6 * (1 - (1 - i / 16) ** 2), 1)
put(impact(.4), T["n65"] - 0.1, 0.45); put(lp(noise(.2), 4000) * env(int(.2 * SR), .002, .18) * .8, T["n65"] + 0.7, 1); boom(T["n65"] + 1.0, 0.8); put(impact(.4), T["n65"] + 1.2, 0.5)
# suppliers: pull out, flags, arrows, port
put(whoosh(1.8), T["selebih"] - 0.3, 0.45)
for k, f in (("india", 880), ("vietnam", 990), ("thailand", 1100)): put(ping(f), T[k], 0.5); put(whoosh(0.9), T[k], 0.2)
put(pop(), T["thailand"] + 0.3, 0.6)
# export ban: stamp slam, cut, window, news card, price jump
boom(T["sekat"] - 0.05, 0.9); put(lp(noise(.25), 3000) * env(int(.25 * SR), .002, .2) * 1.0, T["eksport"], 1)
put(whoosh(0.8), T["ghaib"] - 0.5, 0.4); boom(T["ghaib"] - 0.4, 0.45); put(pop(), T["rak"] - 0.1, 0.8); put(impact(.6), T["melambung"], 0.7)
# who is to blame: ? slam, three suspects
put(whoosh(1.2), T["tapi2"], 0.35); boom(T["siapa"] - 0.1, 0.8)
for k in ("subsidi", "kartel", "tanah2"): put(impact(.4), T[k] - 0.1, 0.5); put(pop(), T[k] - 0.1, 0.7)
# land: fly to Kedah, window, wipe, count
put(whoosh(2.0), T["tanah2"] + 0.1, 0.45); put(ping(990), T["tanah2"] + 1.0, 0.4); put(pop(), T["tanah2"] + 0.7, 0.8); put(whoosh(0.8), T["perumahan"] - 0.3, 0.4)
for i in range(16): put(tick(), T["perumahan"] + 1.1 * (1 - (1 - i / 16) ** 2), 1)
# farmer
put(whoosh(0.9), T["di"] + 0.05, 0.35); put(pop(), T["di"] + 0.1, 0.8); put(pop(), T["petani"] - 0.3, 0.7)
for i in range(16): put(tick(), T["petani"] + 1.2 * (1 - (1 - i / 16) ** 2), 1)
# youth: scale drops, heavy pan, light pan
put(whoosh(1.2), T["tapi3"], 0.35); put(pop(), T["anak"] - 0.2, 0.7); boom(T["sanggup"] - 0.1, 0.6); put(impact(.6), T["penat"], 0.6); put(ping(1320), T["untung"], 0.4)
# ending: poll, komen, outro clicks
put(whoosh(1.6), T["jadi2"] - 0.1, 0.4); put(pop(), T["jadi2"] + 0.2, 0.7); put(impact(.4), T["dasar"] - 0.4, 0.5); put(pop(), T["dasar"] - 0.4, 0.9)
put(impact(.4), T["memilih"] - 0.4, 0.5); put(pop(), T["memilih"] - 0.4, 0.9); put(ping(990), T["komen"] - 0.2, 0.5)
put(whoosh(1.0), T["end_vo"] + 0.3, 0.35); put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
