#!/usr/bin/env python3
"""Sound-effects bed for gas-video (assets/sfx.wav, 48 kHz mono). Every event sits on a visible action, in VO time."""
import os, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 50.0
N = int(SR * DUR); out = np.zeros(N)
rng = np.random.default_rng(11)
import json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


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

beep = lambda f: tone(f, .07, .002, .05) * 0.35
def impact(d=.6):
    s = noise(d); s = lp(s, 900) * env(len(s), .002, d * .9)
    n2 = int(d * SR); tt2 = np.arange(n2) / SR
    sub = np.sin(2 * np.pi * (70 * np.exp(-tt2 * 4) + 45) * tt2) * env(n2, .002, d * .85)
    return (s * 1.2 + sub * 0.9)
def glitch(d=.18):
    s = noise(d); s = s * (np.sign(np.sin(np.arange(len(s)) / SR * 2 * np.pi * 37)) * .5 + .5)
    return lp(s, 5000) * env(len(s), .001, .05)
def ping(f=880):
    a = tone(f, .5, .002, .45); b = tone(f * 2.01, .3, .002, .28); a[:len(b)] += .4 * b
    return a * 0.4
def pop():
    d = .09; n2 = int(d * SR); tt2 = np.arange(n2) / SR
    return np.sin(2 * np.pi * (520 * np.exp(-tt2 * 30) + 180) * tt2) * env(n2, .001, .08) * .6

d = json.load(open(os.path.join(ROOT, "assets", "timing.json"))); W = d["words"]; SC = d["scenes"]
import re
def T(word, n=0):
    c = 0
    for w in W:
        k = re.sub(r"[^\w-]", "", w["text"].lower())
        if (k == word[1:].lower()) if word.startswith("=") else k.startswith(word.lower()):
            if c == n: return w["start"]
            c += 1
    raise KeyError(word)
F = .033
# low drone under everything (gas hiss + hum), swells at TERHAD
n = int(DUR * SR); tt = np.arange(n) / SR
drone = (np.sin(2*np.pi*55*tt) + .5*np.sin(2*np.pi*110*tt) + .25*np.sin(2*np.pi*165*tt)) * env(n, 1.0, 2.0)
drone *= 0.6 + 0.4 * np.clip((tt - 28) / 2, 0, 1) * np.clip((44 - tt) / 2, 0, 1) + 0.0
hiss = lp(noise(DUR), 2500) * env(n, 1.5, 2.0) * 0.25
put(drone * 0.05 + hiss * 0.05, 0, 1)
for _, st, _, _ in SC[1:]: put(glitch(), st - .04, 0.35)
# hook: tug pulses, KAU slam
for k in range(5): put(tone(80, .25, .005, .2), 0.2 + k * 0.9, 0.25)
put(impact(.6), T("kau", 1) + F, 0.8)
# jepun: pings on pins, whoosh on the route, ticks while the year counts, impact on 2048
put(ping(660), T("jepun") + F, 0.8); put(ping(990), T("dah") + 1.4 + F, 0.7)
sw = lp(noise(1.6), 1800) * np.sin(np.linspace(0, np.pi, int(1.6*SR))) ** 2; put(sw, T("dah") + F, 0.35)
for k in range(12): put(beep(900 + 40 * k), T("40") + F + 1.3 * (1 - (1 - k / 11) ** 2), 0.5)
put(pop(), T("kontrak") + F, 0.9); put(impact(.5), T("2048") + .2 + F, 0.6)
# ai: a pop per data centre, buzz on electricity, hit on GAS
for i in range(20): put(pop(), T("tumbuh") + i * 0.07 + F, 0.55)
n2 = int(1.6 * SR); tt2 = np.arange(n2) / SR
buzz = np.sign(np.sin(2*np.pi*(90 + 60*tt2)*tt2)) * env(n2, .05, .4) * .25; put(lp(buzz, 3000), T("elektrik") + F, 0.6)
put(impact(.4), T("gas", 2) + F, 0.6)
# kau: switch clicks, fan whirr, aircond hum
click = lambda: tone(2600, .03, .001, .02) * .6
put(click(), T("lampu") + F, 1); put(click(), T("kipas") + F, 1); put(click(), T("aircond") + F, 1)
n3 = int(1.6 * SR); tt3 = np.arange(n3) / SR
put(lp(noise(1.6), 600) * (0.6 + 0.4*np.sin(2*np.pi*14*tt3)) * env(n3, .1, .5) * .5, T("kipas") + F, 0.5)
put(tone(120, 1.0, .1, .4) * .5, T("aircond") + F, 0.5)
put(impact(.5), T("malam") - 0.1 + F, 0.5)
# terhad: alarm + stamp, pop on quote, whoosh on import
for k in range(3): put(tone(1250, .1, .002, .06) * .3, T("terhad") + F + k * .24, 1)
put(impact(.6), T("terhad") + F, 0.9)
put(pop(), T("menteri") + F, 0.8); put(sw[: int(1.0*SR)], T("beli", 1) + F, 0.35); put(pop(), T("luar") + F, 0.8)
# beralah: heavy hit on the question, a pop per card
put(impact(.8), T("siapa") + F, 0.6)
for w, k in (("jepun", 2), ("syarikat", 1), ("atau", 0)): put(pop(), T(w, k) + F, 0.9)
# komen: three rising beeps on the buttons, final hit
for (w, k), f in zip((("jepun", 3), ("=ai", 3), ("rakyat", 0)), (880, 1100, 1320)): put(tone(f, .15, .002, .12) * .5, T(w, k) + F, 1)
put(pop(), T("komen") + F, 0.9); put(impact(.7), T("rakyat") + 0.5 + F, 0.45)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)
