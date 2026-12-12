#!/usr/bin/env python3
"""Sound bed for masjid-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
def shots(t, n=3, g=0.5):  # muffled distant cracks, no realistic gunfire
    for i in range(n): put(lp(noise(.12), 2200) * env(int(.12 * SR), .001, .11), t + i * 0.16, g * (1 - i * .15))
# hook: flight to the USA, title slam, pings at Milwaukee
put(whoosh(2.6), 0.0, 0.5); boom(0.15, 0.7); put(ping(880), 0.7, 0.35); put(ping(880), 1.95, 0.25)
put(pop(), T["menunaikan"] - 0.1, 0.8); put(impact(.4), T["amerika"], 0.4)
# attacker
put(impact(.6), T["remaja"] - 0.1, 0.6)
for i in range(12): put(tick(), T["n19"] - 0.3 + 0.9 * (1 - (1 - i / 12) ** 2), 1)
put(pop(), T["nazi"] - 0.1, 0.8)
# shots: B/W flash + slam
shots(T["melepaskan"] - 0.1, 3, 0.55); boom(T["tembakan1"] - 0.25, 1.0)
# rehook 1
put(whoosh(1.0), T["tapi1"] - 0.2, 0.3); put(impact(.5), T["seseorang"] - 0.05, 0.5); put(pop(), T["menghentikannya"], 0.9)
# map flight to Wisconsin / Milwaukee
put(whoosh(2.0), T["kejadian"] - 0.3, 0.5); put(ping(990), T["milwaukee"] - 0.1, 0.5); put(pop(), T["wisconsin"] + 0.2, 0.7)
# close-up: car, then shots
put(whoosh(1.6), T["tiba"] - 0.2, 0.45)
for i in range(10): put(lp(noise(.1), 500) * env(int(.1 * SR), .01, .09) * .5, T["tiba"] + i * 0.1, 1)
put(impact(.4), T["keluar"], 0.4); shots(T["tembakan2"] - 0.1, 4, 0.5); boom(T["tembakan2"], 0.6)
# livestream
put(pop(), T["lebih"] - 0.1, 0.9)
for i in range(6): put(tone(1000, .06, .002, .05) * .25, T["lebih"] + 0.2 + i * 0.5, 1)
put(pop(), T["siarkan"] - 0.3, 0.7)
# casualties
put(whoosh(1.0), T["seorang1"] - 0.3, 0.3); boom(T["maut1"], 0.7); put(pop(), T["cedera"] - 0.3, 0.6)
# rehook 2: bright swell + slam
n2 = int(1.2 * SR); tt2 = np.arange(n2) / SR
put(sum(np.sin(2 * np.pi * f * tt2) for f in (440, 554, 659)) * np.linspace(0, 1, n2) ** 2 * env(n2, .01, .3) * .12, T["tapi2"] - 0.3, 1); boom(T["luar"] - 0.15, 0.8)
# hero
put(whoosh(1.0), T["seorang2"] - 0.4, 0.3); put(impact(.5), T["awam"] - 0.05, 0.5); put(impact(.5), T["menembak"] - 0.35, 0.5); boom(T["menembak"] + 0.3, 0.9)
# timeline + maut
for k, d in (("sehingga", -0.1), ("akhirnya", -0.3), ("maut2", -0.1)): put(ping(660), T[k] + d, 0.35)
boom(T["maut2"], 0.8)
# victim 21 (soft)
put(whoosh(1.2), T["bayangkan"] - 0.3, 0.25)
for i in range(12): put(tick(), T["n21"] - 0.3 + 0.9 * (1 - (1 - i / 12) ** 2), 0.8)
put(tone(523, 1.6, .05, 1.4) * .25 + tone(659, 1.6, .05, 1.4) * .18, T["n21"], 1)
# police
put(whoosh(1.0), T["polis"] - 0.3, 0.3); boom(T["heroik"] - 0.1, 0.6); put(pop(), T["percaya"] - 0.3, 0.7)
# ending
put(whoosh(2.0), T["persoalan"] - 0.2, 0.45); boom(T["sampai"] - 0.1, 0.8); put(pop(), T["ketakutan"] - 0.2, 0.9); put(pop(), T["walaupun"] - 0.1, 0.9); put(ping(990), T["beribadah"] - 0.3, 0.5)
put(whoosh(1.2), T["end_vo"] + 0.3, 0.3); put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)


pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
