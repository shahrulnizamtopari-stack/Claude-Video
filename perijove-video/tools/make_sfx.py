#!/usr/bin/env python3
"""Sound bed for perijove-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
assets/story.js (VO time)."""
import os, re, json, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = open(os.path.join(ROOT, "assets", "story.js")).read()
def obj(name):
    o = re.search(r"export const " + name + r" = (\{.*?\});", js, re.S).group(1)
    return {k: float(v) for k, v in re.findall(r"(\w+):\s*([\d.]+)", o)}
B = obj("B"); K = obj("K")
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


# low tense drone under everything (harmonics so phones play it), slow pulse
n = N; tt = np.arange(n) / SR
drone = sum(np.sin(2 * np.pi * f * tt + k) / k for k, f in enumerate([49, 98, 147, 196], 1))
drone *= (0.6 + 0.4 * np.sin(2 * np.pi * tt / 7)) * env(n, 2.0, 2.5)
put(drone * 0.035, 0, 1)
def sub(t, g=0.8):
    n2 = int(SR); t2 = np.arange(n2) / SR
    put(np.sin(2 * np.pi * (110 * np.exp(-t2 * 3) + 38) * t2) * np.exp(-t2 * 2.4), t, g)

# hook: red box, virus dives in, crash + shockwave
put(pop(), K["kosong"], 0.8)
put(whoosh(.8), K["impact"] - 0.75, 0.6); put(impact(.9), K["impact"], 0.9); sub(K["impact"], 0.9)
put(pop(), K["dikesan"] + 0.1, 0.7); put(pop(), B["my"] + 1.0, 0.6); put(pop(), B["my"] + 1.6, 0.5); put(pop(), B["my"] + 1.9, 0.5)
put(impact(.5), K["perijove"], 0.5); put(pop(), K["perijove"] + 0.05, 0.6)
# 24 countries: arcs launch, land with pings, counter ticks
for i in range(8):
    a = K["arc0"] + i * 0.42; put(whoosh(.5), a, 0.15); put(ping(1100 + 60 * i), a + 0.8, 0.3)
n0, n1 = K["arc0"], K["n24_24"]
for i in range(24): put(tick(), n0 + (n1 - n0) * (1 - (1 - i / 24) ** 2), 1)
put(ping(1320), K["n24_24"], 0.5); put(pop(), K["n24_24"] + 0.05, 0.6)
# Canada: pin, bars, count-up, punch
put(pop(), K["ca_ontario"], 0.6); put(pop(), K["ca_ogos"], 0.7)
for i in range(16): put(tick(), K["ca_okt"] + 1.4 * (1 - (1 - i / 16) ** 2), 1)
put(impact(.7), K["ca_okt"] + 0.6, 0.6); sub(K["ca_okt"] + 0.6, 0.5); put(pop(), K["ca_separuh"], 0.8)
# US: red box, 30 dots light up
put(pop(), K["us_pantas"], 0.8); put(impact(.5), K["us_pantas"], 0.4)
for i in range(30): put(tick(), K["us_30"] - 1.6 + 1.6 * (1 - (1 - i / 30) ** 2), 1)
put(ping(990), K["us_30"], 0.5)
# Malaysia: fact, source card + highlight sweep, timeline
put(pop(), K["my_fakta"] + 0.3, 0.8); put(pop(), K["kkm"], 0.8); put(whoosh(.4), K["kkm"] + 0.5, 0.3)
put(pop(), K["tl_tapi"] + 0.1, 0.6); put(ping(880), K["tl_8okt"], 0.5); put(pop(), K["tl_8okt"], 0.7)
for i in range(14): put(tick(), K["tl_8okt"] + 0.2 + 1.0 * (1 - (1 - i / 14) ** 2), 1)
put(ping(660), K["tl_5nov"], 0.4)
# KLIA: planes fly out, three samples
for i in range(3): put(whoosh(1.4), K["klia_planes"] + i * 0.45, 0.25)
put(pop(), K["klia_3"], 0.8); put(impact(.5), K["klia_3"], 0.4)
for i in range(3): put(ping(1600), K["klia_planes"] + i * 0.45 + 1.7, 0.35)
# WHO: card, gauge needle sweeps to low, verdict pills
put(pop(), K["who_pantau"], 0.6)
for i in range(10): put(tick(), K["who_rendah"] - 0.6 + i * 0.06, 1)
put(pop(), K["who_rendah"], 0.8); put(ping(660), K["who_rendah"] + 1.0, 0.4)
put(pop(), K["who_teruk"], 0.7); put(pop(), K["who_dominan"], 0.7)
# beat cuts: whoosh into each new beat
for t in (B["my"] + 0.1, B["n24"] - 0.2, B["ca"] - 0.2, B["us"] - 0.2, B["mytl"] - 0.2, B["klia"] - 0.2, B["who"] - 0.2, B["out"] - 0.2): put(whoosh(1.0), t, 0.3)
# outro: question, red box hit, follow card, click, comment
put(pop(), K["out_q"] + 0.1, 0.7); put(impact(.7), K["out_bersedia"], 0.6); sub(K["out_bersedia"], 0.5)
put(pop(), K["out_follow"], 0.8); put(pop(), K["out_follow"] + 1.4, 1.0); put(ping(990), K["out_follow"] + 1.45, 0.4)
put(pop(), K["out_komen"], 0.8)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
