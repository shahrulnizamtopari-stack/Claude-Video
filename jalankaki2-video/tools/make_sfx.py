#!/usr/bin/env python3
"""Sound-effects bed for jalankaki2-video (assets/sfx.wav, 48 kHz mono). Every event sits on a visible action, in VO time."""
import os, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 60.0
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
# low tension pad, glitch on cuts
n = int(DUR * SR); tt = np.arange(n) / SR
pad = (np.sin(2*np.pi*55*tt) + .5*np.sin(2*np.pi*82.4*tt) + .3*np.sin(2*np.pi*110*tt)) * env(n, 1.0, 2.5)
put(pad * 0.05 + lp(noise(DUR), 1800) * env(n, 1.5, 2.5) * 0.012, 0, 1)
for _, st, _, _ in SC[1:]: put(glitch(), st - .04, 0.35)
# hook: map inset ping, UPDATE stamp
put(ping(880), T("lumba") + .3 + F, 0.7); put(impact(.6), T("update") - .05 + F, 0.85)
# ma: pops on tags, hit on BUKAN PENGANJUR
put(pop(), T("maaf") + F, 0.9); put(pop(), T("kasut") + F, 0.9); put(impact(.4), T("bukan") + F, 0.6)
# menteri: soft rising chime on the jacket, sparkle on negara
for k, f in enumerate((660, 880, 1100)): put(tone(f, .5, .01, .45) * .4, T("jaket") + k * .12 + F, 1)
put(pop(), T("harapnya") + F, 0.8); put(ping(1320), T("negara") + F, 0.5)
# ftaa: pops on rows, stamp + alarm
put(pop(), T("kesilapan") + F, 0.9); put(pop(), T("ketua") + F, 0.9)
put(impact(.6), T("digantung") + .2 + F, 0.9)
for k in range(2): put(tone(1250, .1, .002, .06) * .3, T("digantung") + .25 + F + k * .24, 1)
# keputusan: three ticks for the rows, stamp MASIH KEKAL
for i in range(3): put(beep(900 + 150 * i), T("keputusan") + i * .12 + F, 0.6)
put(impact(.6), T("masih") + .2 + F, 0.9); put(pop(), T("persatuan", 1) + F, 0.7)
# bapa: slam on the quote, pops on demands
put(pop(), T("bapak") + F, 0.7); put(impact(.7), T("bila") + F, 0.9)
put(pop(), T("kenyataan") + F, 0.9); put(pop(), T("maaf", 1) - .2 + F, 0.9)
# sistem: whoosh into the map, pings on the three statuses, hit on SISTEM
sw = lp(noise(1.2), 1800) * np.sin(np.linspace(0, np.pi, int(1.2*SR))) ** 2; put(sw, SC[6][1] + .1, 0.35)
put(ping(990), T("salah") + .2 + F, 0.7); put(ping(990), T("hakim", 1) + .2 + F, 0.7); put(impact(.4), T("kedudukan") + .3 + F, 0.6)
put(impact(.7), T("betulkan") + F, 0.8)
# poll: two button beeps, final soft hit
put(tone(880, .15, .002, .12) * .5, T("cukup") + F, 1); put(tone(660, .15, .002, .12) * .5, T("ditukar") + F, 1)
put(pop(), T("ditukar") + .5 + F, 0.8); put(impact(.7), T("ditukar") + 1.2 + F, 0.4)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)
