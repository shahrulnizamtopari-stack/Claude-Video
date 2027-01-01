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

# camera flights
for k in ("rupanya", "menurut", "n14", "jumlah", "peg", "seorang", "tangkap", "pulang", "sprm", "kejut", "siasatan"): put(whoosh(1.3), T[k] - 0.3, 0.33)
# slams
for k, g in (("k96", .95), ("cuma", .6), ("hujung", .8), ("n21", .9), ("tan", .7), ("didakwa", 1), ("tangkap", .7), ("diburu", .9), ("y2020", 1), ("awal", .7), ("belum", .8), ("sabit", .4), ("macam", .6), ("lepas", .9)): put(impact(.8), T[k], g)
# bags and X-ray
for i in range(5): put(pop(), 1.2 + i * .08, .6); put(ping(1100), 1.9 + (130 + i * 148) / 860, .3)
n = int(1.0 * SR); tt = np.arange(n) / SR; put(np.sin(2 * np.pi * (300 + 500 * tt) * tt) * env(n, .05, .2) * .2, 1.9, 1)
# calendar rewind, year rewind
for i in range(16): put(tick(), T["sejak"] - .45 + i * .055, 1.2); put(tick(), T["kejut"] + .5 + i * .16, 1.3)
# 21 flights: light swish + arrival ping each (times as FLY in film.js)
for i in range(21):
    t0 = T["kemudahan"] + .1 + i * ((T["n21"] - T["kemudahan"] - 1.15) / 20); put(whoosh(.5), t0, .16); put(ping(700 + i * 22), t0 + 1.05, .28)
# cards, pins, people, blocks
for k in ("menteri", "n14", "n7", "jumlah", "nilai", "tiga", "terima", "itu", "tapi"): put(pop(), T[k] - .05, .9)
for k in ("labuan", "tawau", "indo", "sprm"): put(ping(660), T[k], .45)
for i in range(3): put(pop(), T["peg"] + .1 + i * .12, .6); put(pop(), T["awam"] - .55 + i * .12, .6); put(pop(), T["tiga"] + i * .15, .7)
for i in range(30): put(pop() * .6, T["kira"] + .15 + i * .045, .45)
for i in range(14): put(tick(), T["nilai"] + .1 + i * .07, 1)
# gavel second knock, home flight, radar pings, envelope, scales
put(impact(.3), T["didakwa"] + .22, .5); put(whoosh(1.5), T["pulang"] + .1, .35)
for i in range(3): put(ping(1250), T["ketua"] + i * .8, .4)
put(whoosh(.9), T["terima"], .4); put(ping(520), T["rasuah"] + .5, .4); put(ping(440), T["siasatan"] + .2, .4)
# bubbles, comment, outro clicks
for i in range(3): put(pop(), T["tapi2"] + .3 + i * .55, .9)
put(pop(), T["komen"] - .05, 1.1); put(pop(), T["end_vo"] + 1.45, 1); put(pop(), T["end_vo"] + 1.95, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
