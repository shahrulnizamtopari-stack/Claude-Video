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
# hook: globe flies in to Borneo, flags fill, IKN pin + rings, cost struck and corrected
put(whoosh(1.8), 0.0, 0.45); boom(0.2, 0.5); put(ping(660), 0.5, 0.35)
put(pop(), T["ibu"] - 0.1, 0.8); put(ping(880), T["ibu"], 0.35); put(pop(), T["beratus"] - 0.2, 0.7)
put(lp(noise(.25), 3000) * env(int(.25 * SR), .002, .2) * 0.9, T["ringgit"] + 0.5, 1); boom(T["ringgit"] + 0.85, 0.7)
put(whoosh(0.8), T["sebelah"] - 0.1, 0.35); put(tick(), T["sebelah"] + 0.1, 1); put(pop(), T["sabah"] - 0.1, 0.6); put(pop(), T["sarawak"] - 0.1, 0.6)
# options
put(whoosh(1.0), T["nusantara"] - 0.3, 0.35); put(pop(), T["lubuk"] - 0.3, 0.9); put(ping(990), T["lubuk"], 0.35)
boom(T["ancaman"] - 0.1, 0.7); put(pop(), T["ancaman"] - 0.2, 0.9)
# Jakarta -> IKN
put(whoosh(1.6), T["atas"], 0.45); put(whoosh(1.4), T["pentadbiran"], 0.35); put(pop(), T["pentadbiran"], 0.7); put(impact(.5), T["pindah"], 0.5); put(ping(880), T["kalimantan"], 0.35)
# spillover
put(whoosh(1.4), T["limpahan"] - 0.3, 0.4)
for k, f in (("pelaburan", 880), ("perdagangan", 990), ("pelancongan", 1100)): put(pop(), T[k] - 0.1, 0.8); put(ping(f), T[k], 0.3)
put(pop(), T["sabah2"] - 0.3, 0.5); boom(T["meletup"] - 0.1, 0.7)
for i in range(4): put(pop(), T["meletup"] - 0.2 + i * 0.08, 0.5)
# ASEAN pull-out
put(whoosh(1.8), T["malah"] - 0.1, 0.45); put(impact(.5), T["ramal"] + 0.2, 0.55); put(ping(1320), T["pertumbuhan"], 0.35)
# dark side
put(whoosh(1.2), T["tapi2"], 0.4); boom(T["tunggu"] - 0.05, 0.9); put(impact(.6), T["sisi"], 0.55)
put(whoosh(1.2), T["bila2"], 0.35); put(pop(), T["gergasi"], 0.6)
for i in range(3): put(whoosh(0.7), T["pekerja"] + i * 0.2, 0.25)
put(pop(), T["profesional"] - 0.2, 0.7); put(impact(.6), T["disedut"], 0.6); boom(T["disedut"], 0.4); put(pop(), T["gaji"] - 0.2, 0.6)
# risks
put(whoosh(1.2), T["belum2"], 0.35)
for k in ("sempadan", "kos", "alam"): put(impact(.4), T[k] - 0.15, 0.5); put(pop(), T[k] - 0.15, 0.8)
# ending
put(whoosh(1.4), T["jadi"], 0.4); put(pop(), T["peluang"] - 0.3, 0.9); put(ping(990), T["keemasan"], 0.35); put(pop(), T["penonton"] - 0.3, 0.9)
put(ping(990), T["komen"] - 0.2, 0.5)
put(whoosh(1.0), T["end_vo"] + 0.3, 0.35); put(pop(), T["end_vo"] + 1.6, 1); put(pop(), T["end_vo"] + 2.1, 1)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
