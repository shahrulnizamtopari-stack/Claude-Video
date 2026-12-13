#!/usr/bin/env python3
"""Sound-effects bed for dera-video (assets/sfx.wav, 48 kHz mono). Every event sits on a visible action, in VO time.
No impact sounds on the abuse lines (scene 3): only soft keys. Beats come from assets/beats.json (tools/build_story.py)."""
import json, os, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(os.path.join(ROOT, "assets", "beats.json"))); T, C, DUR = B["T"], B["CUT"], B["DUR"]
SR = 48000; N = int(SR * DUR); out = np.zeros(N)
rng = np.random.default_rng(7)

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
def impact(d=.6):
    s = lp(noise(d), 900) * env(int(d * SR), .002, d * .9)
    n2 = int(d * SR); tt2 = np.arange(n2) / SR
    return s * 1.2 + np.sin(2 * np.pi * (70 * np.exp(-tt2 * 4) + 45) * tt2) * env(n2, .002, d * .85) * .9
def glitch(d=.18):
    s = noise(d) * (np.sign(np.sin(np.arange(int(d * SR)) / SR * 2 * np.pi * 37)) * .5 + .5)
    return lp(s, 5000) * env(len(s), .001, .05)
def ping(f=880):
    a = tone(f, .5, .002, .45); b = tone(f * 2.01, .3, .002, .28); a[:len(b)] += .4 * b; return a * .4
def pop():
    d = .09; n2 = int(d * SR); tt2 = np.arange(n2) / SR
    return np.sin(2 * np.pi * (520 * np.exp(-tt2 * 30) + 180) * tt2) * env(n2, .001, .08) * .6
def key(): return lp(noise(.03), 3500) * env(int(.03 * SR), .001, .025) * .8
def tick(): return (tone(2400, .025, .001, .02) + lp(noise(.025), 6000) * .3) * .5
def whoosh(d=1.2):
    s = noise(d); n2 = len(s); fc = np.linspace(300, 2500, n2); y = np.empty(n2); acc = 0.0
    for i in range(n2): a = 1 - np.exp(-2 * np.pi * fc[i] / SR); acc += a * (s[i] - acc); y[i] = acc
    return y * env(n2, d * .6, d * .4)
beep = lambda f: tone(f, .07, .002, .05) * .35
O = 0.033  # one frame

# low drone under the case (red section), fades at the close
n = int(C["s9"] * SR); tt = np.arange(n) / SR
drone = (np.sin(2 * np.pi * 55 * tt) + .5 * np.sin(2 * np.pi * 110.4 * tt) + .25 * np.sin(2 * np.pi * 165 * tt)) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.5 * tt))
put(drone * env(n, 1.0, 2.0) * .05, 0, 1)
# soft pad at the close (ice)
n = int((DUR - C["s9"]) * SR); tt = np.arange(n) / SR
pad = sum(np.sin(2 * np.pi * f * tt) for f in (220, 277.2, 329.6)) / 3
put(pad * env(n, 2.0, 2.5) * .05, C["s9"], 1)

# hook: slam + clock ticks every second
put(impact(.7), T["j13"] + O, .8)
k = T["itu"]
while k < C["s2"]: put(tick(), k + O, .7); k += 1.0
put(impact(.4), T["empat"] + O, .45)
# cuts: glitch
for c in ("s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9"): put(glitch(), C[c] - .04, .35)
# map dives + pings
put(whoosh(1.4), C["s2"], .35); put(whoosh(1.2), C["s5"], .3)
put(ping(660), T["ajil"] + O, .8)
put(pop(), T["hulu"] + O, .8)
# scene 3: soft keys only (no hits)
for a in ("didakwa2", "menumbuk", "memijak", "mengetuk", "batu"):
    for j in range(5): put(key(), T[a] + O + j * .045, .45)
# scene 4: counter clicks 0 -> 13
for j in range(13): put(beep(900 + 40 * j), T["t13"] - .55 + .55 * (1 - (1 - j / 12) ** 0.33) + O, .5)
# scene 5: fast clock ticks through the night, then silence at 09:00
k = C["s5"] + .2
while k < T["pukul9"] - .05: put(tick(), k + O, .45); k += .12
put(ping(990), T["hospital"] + O, .6)
put(impact(.9), T["pukul9"] + O, .5)
# scene 6: printer-like keys per row
for a in (T["bedah"] + .4, T["terputus"] - .1, T["hentakan"] - .05, T["diperut"] - .05, T["diperut"] + .4):
    for j in range(4): put(key(), a + O + j * .04, .4)
# scene 7: beep per field, hit on 2
for a in (T["t32"] - .15, T["ditahan"] - .05, T["ujian"] - .05, T["rekod"] - .6): put(beep(1200), a + O, .7)
for j in range(3): put(beep(1600), T["positif"] + O + j * .2, .6)
put(impact(.45), T["dua"] + O, .6)
# scene 8: one low hit on 302, card pop, stamp thunk
put(impact(.8), T["s302"] + O, .85)
put(pop(), T["bunuh"] + .4 + O, .8)
put(impact(.45), T["siasatan"] + O, .7)
# scene 9: pops for checks, keys for 15999, soft final hit
for a in (T["lebam"] - .15, T["takut"] - .05, T["menangis2"] - .05): put(pop(), a + O, .7)
put(pop(), T["telefon"] + O, .6)
for j in range(5): put(key(), T["n15999"] - .05 + j * .16 + O, .5)
put(impact(.7) * .5, T["nyawa"] + O, .35)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk, DUR)
