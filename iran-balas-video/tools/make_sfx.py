#!/usr/bin/env python3
"""Sound bed for iran-balas-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
j0, j1 = int((T["buat"] - .5) * SR), int((T["jadi2"] - .1) * SR); drone[j0:j1] *= .25  # quiet bed under the lights
put(drone * 0.035, 0, 1)

def boom(t, g=0.9):
    n = int(1.2 * SR); tt = np.arange(n) / SR
    put(np.sin(2 * np.pi * (110 * np.exp(-tt * 3) + 38) * tt) * np.exp(-tt * 2.4), t, g); put(impact(.8), t, g * 0.8)
def count(t, d=1.2, k=16):
    for i in range(k): put(tick(), t + d * (1 - (1 - i / k) ** .5), 1)
def hit(t, g=.6, d=.5): put(impact(d), t, g)
def wh(t, g=.4, d=.8): put(whoosh(d), t, g)
# 0 hook: two faces, then they part and the strikes land on "Amerika"
wh(0, .3); boom(T["balas"], 1.2); wh(T["sasarannya"] - .05, .5, .8); wh(T["amerika"] - .75, .45, .9); boom(T["amerika"] + .02, 1.3); hit(T["amerika"] + .2, .6); hit(T["awam"], .8)
# 1 four bases: incoming whistle then a hit on each name
wh(T["sabtu"] - .2, .35); hit(T["empat"], .6)
for k in ("minhad", "udeid", "salem", "saudi"): wh(T[k] - .85, .4, .9); boom(T[k] + .03, .9); put(ping(660), T[k] + .05, .3)
# 2 claim
wh(T["iran2"] - .1, .45, 1.1); boom(T["iran2"] + 1.3, .7); wh(T["tapi2"] - .1, .35, .5); boom(T["disahkan"] - .15, 1.0)
# 3 embassy: two drone motors, then the fire
wh(T["kedutaan"] - .1, .45, 1.1)
def motor(t0, t1, f0, g):
    n_ = int((t1 - t0) * SR); q = np.linspace(0, 1, n_); ph = np.cumsum(f0 * (1 + .25 * q ** 2)) / SR; put(sum(((ph * k) % 1 - .5) / k for k in (1, 2, 3)) * (.15 + .85 * q ** 2) * env(n_, .2, .04), t0, g)
motor(T["terbakar"] - 1.65, T["terbakar"] - .2, 92, .16); motor(T["terbakar"] - 1.5, T["terbakar"] - .04, 104, .14)
boom(T["terbakar"] - .2, 1.2); hit(T["terbakar"] - .04, .7); wh(T["tapi3"], .35, .5); hit(T["bukan"], .35)
# 4 interceptions: burst in the sky, debris lands
wh(T["sekarang"] - .1, .45, 1.2)
for k, d in (("belas", -.8), ("kuwait2", -.6), ("dubai", -.6)): wh(T[k] + d - .6, .3, .7); hit(T[k] + d, .6); hit(T[k] + d + .75, .5)
for i, d in enumerate((.2, .55, .9)): hit(T["semua"] + d, .45); hit(T["semua"] + d + .75, .4)
# 5 Iran
wh(T["iran4"] - .4, .35, 1.2); count(T["iran4"] + .4, T["tujuh"] - T["iran4"] - .1, 24); count(T["semula"] - .1, .8, 16); hit(T["semula"] + .7, .6); put(ping(420), T["lapan"], .7)
# 6 strait
wh(T["dan3"] - .1, .45, 1.2); hit(T["selat"], .35); boom(T["ditutup"] - .05, 1.3); wh(T["penunjuk"] - .2, .3, .5); count(T["brent"], .5, 10); hit(T["seratus"], .7)
# 7 two stories
wh(T["trump"] - .1, .45, 1.1); boom(T["trump"] + .22, .8); wh(T["iran7"] - .2, .35, .5); boom(T["iran7"] + .15, .8); boom(T["dahsyat"], 1.0)
wh(T["buat"] + .9, .25, 1.2)
# 8 lights: nearly silent, soft bells as they appear
for i in range(7): put(ping(523 * (1, 1.2, 1.5, 1.8, 2, 2.4, 3)[i]), T["mati"] - 1.0 + i * .2, .1)
put(ping(262), T["ditanya"], .25)
# 9 question and outro
wh(T["jadi2"] - .1, .35); hit(T["siapa2"], .6); put(pop(), T["berhenti"] - .1, 1); put(pop(), T["berhenti"] + .3, 1); put(ping(990), T["komen"], .5)
wh(T["end_vo"] + .8, .3); put(pop(), T["end_vo"] + 2.1, 1); put(pop(), T["end_vo"] + 2.6, 1)
pk = np.max(np.abs(out)); out = np.tanh(out / pk * 1.6); out = out / np.max(np.abs(out)) * .85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
