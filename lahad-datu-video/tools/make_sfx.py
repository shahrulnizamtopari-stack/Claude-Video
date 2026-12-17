#!/usr/bin/env python3
"""Sound bed for lahad-datu-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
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
for t in (0.0, T["lapan"], T["polis2"], T["peta"] - 0.2, T["mahkamah"], T["pendakwa"], T["hari"], T["tapi3"]):
    put(whoosh(1.4), t, 0.35)
# zoom punches (as ZP)
for k in ("tujuh", "k838", "polis1", "pintas", "tanjung", "senapang", "k34", "dua2", "sitangkai", "hanyut", "timur", "barat", "k120",
          "basilan", "trauma", "y2013", "mengaku", "k15", "rayu", "penuh"):
    put(whoosh(.55), T[k] - 0.2, 0.3)
# hook slams
put(impact(.8), T["tujuh"], 0.8); put(impact(.5), T["enam"], 0.5); put(impact(.5), T["k838"], 0.5); put(impact(.9), T["polis1"], 1.0)
# boat engine purr on the approach
n = int(2.6 * SR); tt = np.arange(n) / SR
put(lp(noise(2.6), 300) * (0.6 + 0.4 * np.sin(2 * np.pi * 32 * tt)) * env(n, .3, .8) * 0.5, T["malam"], 1)
put(impact(.6), T["pintas"], 0.7)
# pins
for k in ("lapan", "tawi1", "sitangkai", "bongao1", "lahad2", "basilan", "gabenor"): put(ping(660), T[k] + 0.6 if k == "lapan" else T[k], 0.45)
# weapons pop, magazines tick
for i in range(3): put(pop(), T["senapang"] - 0.35 + i * 0.12, 0.8)
for i in range(3): put(pop(), T["pistol"] - 0.35 + i * 0.12, 0.8)
for i in range(34): put(tick(), T["k34"] - 0.2 + i * 0.025, 0.8)
for i in range(14): put(tick(), T["kelopak"] + 1.0 * (1 - (1 - i / 14) ** 2), 1)
# engine dies
put(tone(90, .5, .01, .4) * .5, T["enjin"], 0.6)
# red line drawing + distance tags
n = int(1.6 * SR); tt = np.arange(n) / SR
put(np.sin(2 * np.pi * (200 + 260 * tt) * tt) * env(n, .05, .3) * .25, T["lahad2"] - 0.2, 1)
put(impact(.4), T["k60"] - 0.2, 0.45); put(impact(.6), T["k120"] - 0.2, 0.7); put(impact(.5), T["barat"], 0.5)
# photos
for k in ("sitangkai", "bongao1"): put(pop(), T[k], 0.7)
# stamps + stats
put(impact(.9), T["y2013"], 1.0); put(impact(.7), T["mengaku"], 0.8)
for i in range(12): put(tick(), T["k15"] - 0.2 + 0.8 * (1 - (1 - i / 12) ** 2), 1)
put(impact(.7), T["k15"], 0.7)
# cards in
for k in ("pintas", "polis2", "sangka", "pendakwa", "hukuman", "gabenor", "pada"): put(pop(), T[k], 0.8)
# poll
put(pop(), T["dihantar"], 0.9); put(pop(), T["jalani"], 0.9); put(pop(), T["penuh"] + 0.2, 0.7); put(pop(), T["penuh"] + 0.55, 0.7)
# outro clicks
put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
