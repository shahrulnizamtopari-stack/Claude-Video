#!/usr/bin/env python3
"""Sound bed for upsr-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something on screen.
Times come from assets/times.json (written by tools/build.py)."""
import os, json, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = json.load(open(os.path.join(ROOT, "assets", "times.json"))); A = J["A"]; DUR = J["TOTAL"]; CUTS = J["CUTS"]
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
def thunk(d=.5):
    n = int(d * SR); tt = np.arange(n) / SR
    body = np.sin(2 * np.pi * (90 * np.exp(-tt * 9) + 48) * tt) * env(n, .001, d * .9)
    return body + lp(noise(d), 1200) * env(n, .001, d * .97) * 0.8
def glitch(d=.16):
    s = noise(d) * (np.sign(np.sin(2 * np.pi * 37 * np.arange(int(d * SR)) / SR)) * .5 + .5)
    return lp(s, 5000) * env(len(s), .002, .05) * .5
def beep(f=1320, d=.07): return tone(f, d, .002, .03) * .35
def tick(): return tone(2600, .022, .001, .018) * .25
def pop():
    d = .09; n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (520 * np.exp(-tt * 30) + 180) * tt) * env(n, .001, .08) * .6
def whoosh(d=.6):
    s = noise(d); tt = np.linspace(0, 1, len(s)); return lp(s, 1600) * np.sin(np.pi * tt) ** 2 * .7
def ping(f=880):
    a = tone(f, .5, .002, .45); b = tone(f * 2.01, .3, .002, .28); a[:len(b)] += .4 * b; return a * .4

# low hum bed
tt = np.arange(N) / SR
hum = sum(np.sin(2 * np.pi * f * tt) / k for k, f in enumerate([50, 100, 150, 200], 1)) * (0.7 + 0.3 * np.sin(2 * np.pi * tt / 7))
put(hum * env(N, 1.5, 2.5) * 0.03, 0, 1)
for t in CUTS: put(glitch(), t - 0.06, 0.9)
# hook
put(whoosh(.5), 0, .5); put(pop(), 0.05, .8); put(pop(), 0.18, .8)
put(thunk(.6), A["dimansuh"] - 0.05 + .16, 1.0)
for k in (0, .25): put(pop(), A["dua"] + k, .9)
# fasa 1 / 2 timeline pings + photos
for k in ("k2010", "k2014", "k2021", "k2022"): put(ping(990), A[k], .5)
put(ping(990), A["jan"] + .05, .5)
for k, d in (("muh", -0.9), ("razi", -0.8), ("menteri", -0.3)): put(whoosh(.5), A[k] + d - .1, .6)
put(thunk(.3), A["diganti"], .5); put(pop(), A["pt3a"], .9)
m0 = A["terlalu"] - 0.3
for i in range(14): put(beep(700 + i * 70, .05), m0 + 1.3 * (i / 14) ** 0.6, .8)
put(thunk(.4), A["terlalu"] + 1.0, .7)
# stamps
for k in ("upsr", "henti", "takakan"): put(thunk(.6), A[k] - 0.05 + .16, 1.0)
for i in range(16): put(tick(), A["k1700"] - 0.3 + 1.0 * (1 - (1 - i / 16) ** 2), 1)
# sebab / kontro tiles
for k in ("kpm", "nutp", "ibu", "pibg"): put(pop(), A[k], .8)
for k in ("kurang", "elak", "beralih"): put(pop(), A[k] - .1, 1); put(beep(1500 if k == "beralih" else 500, .08), A[k] + .5, .8)
put(glitch(.3), A["kontro"] - .05, 1.0); put(thunk(.5), A["kontro"], .7)
for k in ("motivasi", "m3", "nilai"): put(pop(), A[k] - .25, 1); put(beep(440, .1), A[k] - .1, .6)
for i in range(6): put(beep(600 - i * 60, .06), A["motivasi"] + .1 + i * .17, .6)
# fad card
put(whoosh(.5), A["fokus"] - .2, .6); put(pop(), A["fokus"], .9)
# twist
put(glitch(.25), A["okt"], .9)
for i in range(22): put(tick(), A["k400"] - 0.1 + 1.3 * (1 - (1 - i / 22) ** 2), 1)
put(thunk(.5), A["k400"] + 1.2, .7)
# end
put(whoosh(.5), A["tanpa"] - .3, .6); put(pop(), A["tanpa"], 1)
put(whoosh(.5), A["atau"] - .3, .6); put(pop(), A["atau"], 1)
put(pop(), A["komen"], 1); put(ping(1320), A["komen"] + .05, .5)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", DUR, round(pk, 2))
