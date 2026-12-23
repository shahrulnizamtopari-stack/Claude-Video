#!/usr/bin/env python3
"""Sound effects for pru16-video (assets/sfx.wav). Synth palette from ecrl-video, event times = the beats in assets/film.js."""
import json, os, sys, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 58.8
N = int(SR * DUR); out = np.zeros(N)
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
def whoosh(d=.38):
    n = int(d * SR); s = noise(d); tt = np.arange(n) / SR
    s = lp(s, 2600) - lp(s, 300); e = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2
    return s * e * 1.4
def pop():
    d = .1; n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (620 * np.exp(-tt * 28) + 200) * tt) * env(n, .001, .09) * .7
def tick(f=2100): return tone(f, .035, .001, .03) * .35
def ching(f=1900):
    a = tone(f, .35, .002, .33); c = tone(f * 1.5, .25, .002, .23); a[:len(c)] += .5 * c
    return a * .25
def impact(d=.6):
    s = noise(d); s = lp(s, 800) * env(len(s), .002, d * .9)
    n = int(d * SR); tt = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (75 * np.exp(-tt * 4) + 42) * tt) * env(n, .002, d * .85)
    return s * 1.1 + sub * 1.0
def ding():
    a = tone(1320, .9, .002, .85); c = tone(1980, .6, .002, .55); a[:len(c)] += .4 * c
    return a * .35
def drain(d=.68):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 900 * np.exp(-tt * 2.6) + 120
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .01, .2) * .35
def pulse():
    d = .5; n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * 110 * tt) * np.exp(-tt * 6) * .6
F = 0.033
def square(f, d, g=.25):
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sign(np.sin(2 * np.pi * f * tt)) * env(n, .003, .02) * g
def buzzer(d=.5): return lp(square(220, d, 1.0) + square(331, d, .6), 2500) * .4
def chime():   # station "ding-dong"
    a = tone(988, .9, .003, .85) * .5; b_ = tone(784, 1.1, .003, 1.05) * .5
    s = np.zeros(int(1.5 * SR)); s[:len(a)] += a; i = int(.42 * SR); s[i:i + len(b_)] += b_[:len(s) - i]
    return s
def knock():
    d = .09; n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 160 * tt) * np.exp(-tt * 55) + lp(noise(d), 1500) * np.exp(-tt * 70) * .6) * .9
def rumble(d=1.6):
    n = int(d * SR); tt = np.arange(n) / SR; s = lp(noise(d), 180) * 3
    s += np.sin(2 * np.pi * (40 + 30 * tt / d) * tt) * .5
    return s * np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 1.5
def slide(d=.45):
    n = int(d * SR); tt = np.arange(n) / SR; s = lp(noise(d), 900) - lp(noise(d), 200)
    return s * np.sin(np.pi * tt / d) * .9
def coins():
    s = np.zeros(int(.6 * SR))
    for k, f in enumerate((2600, 3100, 2800, 3400, 3000)):
        c = ching(f); i = int(k * .07 * SR); s[i:i + len(c)] += c[:len(s) - i]
    return s

def lpv(x, fc):  # fast FFT low-pass for long sounds
    f = np.fft.rfft(x); w = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f / (1 + (w / fc) ** 4), len(x))
lp = lpv
def riser(d=1.0):
    n = int(d * SR); tt = np.linspace(0, 1, n); s = lpv(noise(d), 5000) * tt ** 3 * .7
    return s + .3 * np.sin(2 * np.pi * np.cumsum(180 + 1100 * tt ** 2) / SR) * tt ** 2.5
def boom(d=1.5):
    n = int(d * SR); tt = np.arange(n) / SR; s = np.sin(2 * np.pi * (90 * np.exp(-tt * 7) / 7 * -1 + 38 * tt)) * np.exp(-tt * 2.6)
    return s * 1.3 + lpv(noise(d), 2200) * np.exp(-tt * 9) * 1.0
def clack(k=0): return (tone(300 + 25 * k, .09, .001, .085) + lpv(noise(.09), 3500) * np.exp(-np.arange(int(.09 * SR)) / SR * 60) * .8) * .8
def glitch(d=.2):
    s = np.zeros(int(d * SR)); m = len(s) // 8
    for k in range(8): s[k * m:(k + 1) * m] = square(rng.choice([180, 420, 900, 1500, 70]), m / SR + .001, .3)[:m] * (rng.random() > .3)
    return s
CUTS = [2.6, 5.45, 8.45, 12.3, 13.9, 15.15, 17.42, 18.62, 20.72, 24.05, 25.85, 27.95, 30.45, 32.3, 36.9, 38.2, 42.62, 45.3, 46.9, 49.85, 51.82, 54.05, 55.7]
for c in CUTS: put(whoosh(.45), c - .24, .62)
put(boom(1.2), 0, .7); put(whoosh(.7), 0, .6); put(coins(), .2, .5); put(riser(.8), .48, .35); put(boom(), 1.28, .95); put(coins(), 1.35, .8)
for k in range(11): put(slide(.22), 3.5 + k * .2, .35); put(tick(1500), 3.72 + k * .2, .3)
put(boom(.8), 4.79, .55)
for k in range(8): put(tick(900 + 60 * k), 5.35 + k * .05, .5)
put(buzzer(.35), 6.0, .5); put(pop(), 6.02, .6); put(rumble(1.7), 6.35, .9)
for k in range(15): put(clack(k % 5), 6.45 + k * .044, .35)
put(impact(.5), 6.45, .8)
put(whoosh(.5), 8.45, .5); put(riser(.75), 8.49, .5); put(boom(1.7), 9.24, 1.2); put(glitch(), 9.25, .5); put(impact(.4), 10.4, .6); put(impact(.4), 11.62, .6)
put(boom(1.1), 13.03, .9); put(glitch(), 13.05, .35); put(pop(), 13.95, .7); put(pop(), 14.13, .7)
for k in range(16): put(pop(), 15.75 + k * .07, .28)
put(impact(.5), 16.7, .8); put(boom(1.1), 18.32, .9); put(glitch(), 18.34, .35)
for k, t in enumerate((19.24, 19.45, 19.66, 19.88, 20.1)): put(ching(900 + 170 * k), t, 1.0); put(clack(k), t, .7)
put(boom(.9), 20.95, .8); put(boom(1.0), 21.45, .85); put(ding(), 22.8, .45); put(pop(), 22.22, .6)
for k in range(24): put(slide(.12), 24.0 + k * .06, .3); put(tick(1200 + 20 * k), 24.02 + k * .06, .3)
put(coins(), 24.3, .7); put(coins(), 25.0, .6); put(impact(.4), 24.4, .6)
for k in range(18): put(tick(2400 + 200 * (k % 3)), 26.4 + k * .05, .5)
for k in range(20): put(pop(), 28.0 + k * .082, .42)
put(ding(), 29.75, .8); put(boom(.7), 29.9, .4)
put(drain(.6), 30.5, .4); put(pulse(), 30.8, .7); put(pulse(), 31.15, .7); put(impact(.5), 31.3, .8); put(glitch(), 31.74, .5)
for k in range(6): put(slide(.3), 32.35 + k * .14, .6)
put(whoosh(.6), 34.05, .6); put(ching(1500), 34.7, 1.2); put(riser(.45), 36.85, .4); put(boom(1.4), 37.28, 1.15); put(clack(), 37.28, .9)
for k in range(12): put(clack(k), 39.3 + k * .148 + .3, .75 + .03 * k)
put(riser(1.6), 40.0, .5); put(boom(2.0), 41.6, 1.4); put(impact(.8), 41.6, 1.0); put(glitch(), 41.62, .5)
for k in range(14): put(clack(k % 7), 41.95 + rng.random() * .7, .3)
put(boom(1.0), 42.83, .8); put(boom(1.4), 43.88, 1.0); put(pop(), 44.17, .6)
for k in range(12): put(tick(2300 - 90 * k), 45.37 + k * .085, .9)
put(slide(.6), 47.0, .6); put(slide(.6), 47.6, .6); put(slide(.5), 48.25, .6); put(slide(.5), 48.8, .6); put(pop(), 48.27, .7); put(impact(.6), 49.02, .7); put(coins(), 49.05, .5)
for k in range(3): put(tone(420 + 120 * k, .3, .004, .28), 49.87 + k * .22, .4)
put(riser(.5), 50.88, .5); put(boom(1.8), 51.38, 1.3); put(pop(), 52.0, .6); put(boom(.7), 52.8, .5); put(pop(), 54.05, .6); put(boom(.7), 54.38, .5)
for k in range(9): put(slide(.2), 53.3 + k * .5, .25)
put(pop(), 55.9, .6); put(pop(), 56.0, .8); put(ding(), 56.1, .6)
out = np.tanh(out * .9); pk = np.max(np.abs(out)); out = out / pk * .85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)
