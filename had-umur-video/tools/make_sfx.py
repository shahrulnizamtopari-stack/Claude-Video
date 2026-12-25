#!/usr/bin/env python3
"""Sound-effects bed for had-umur-video (assets/sfx.wav, 48 kHz mono). Every sound sits on a visible action, in VO time."""
import json, os, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 57.92
N = int(SR * DUR); out = np.zeros(N)
rng = np.random.default_rng(7)

def lp(x, fc):                               # one-pole low-pass as a short FIR (fast)
    a = 1 - np.exp(-2 * np.pi * fc / SR); k = min(len(x), int(9 / a)); h = a * (1 - a) ** np.arange(k)
    n = 1 << int(np.ceil(np.log2(len(x) + k))); return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]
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
    s = lp(s, 2600) - lp(s, 300)
    e = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2
    return s * e * 1.4
def pop():
    d = .1; n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (620 * np.exp(-tt * 28) + 200) * tt) * env(n, .001, .09) * .7
def tick(f=2100): return tone(f, .035, .001, .03) * .35
def ching(f=1900):
    a = tone(f, .35, .002, .33); b = tone(f * 1.5, .25, .002, .23); a[:len(b)] += .5 * b
    return a * .25
def impact(d=.6):
    s = noise(d); s = lp(s, 800) * env(len(s), .002, d * .9)
    n = int(d * SR); tt = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (75 * np.exp(-tt * 4) + 42) * tt) * env(n, .002, d * .85)
    return s * 1.1 + sub * 1.0
def ding():
    a = tone(1320, .9, .002, .85); b = tone(1980, .6, .002, .55); a[:len(b)] += .4 * b
    return a * .35
def drain(d=.68):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 900 * np.exp(-tt * 2.6) + 120
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .01, .2) * .35
def send():
    d = .22; n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (500 + 1400 * tt / d) * tt) * env(n, .005, .12) * .4
F = 0.033  # one frame of anticipation

B = json.load(open(os.path.join(ROOT, "assets", "beats.json"))); W = B["words"]; ST = {a: b for a, b, _ in B["scenes"]}
def T(p, after=0.0):
    ps = p.split()
    for i in range(len(W)):
        if W[i][1] >= after - 1e-6 and all(i + k < len(W) and W[i + k][0].startswith(q) for k, q in enumerate(ps)): return W[i][1]
    raise SystemExit("no phrase " + p)
def boom(d=1.6):   # deep drum for the emotional hits
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(58 * np.exp(-tt * 3) + 36) / SR) * np.exp(-tt * 2.6) * 1.3 + lp(noise(d), 260) * np.exp(-tt * 7) * .9

def thud(): return impact(.4) * .8
# cuts
SOFT = ("anak", "cakap", "kita")
for sid, st in ST.items():
    if sid == "umur": continue
    put(whoosh(.55 if sid in SOFT else .38), st - .2, .18 if sid in SOFT else .38)
# 01 wheel clicks, lands on 15, screen shuts
for t in (T("tanya"), T("umur"), T("16")): put(tick(1500), t + F, 1.0)
put(pop(), T("bawah") + .13, .7); put(impact(.4), T("16") + F, .5); put(drain(.5), T("ditutup") - .2, .5); put(impact(.55), T("ditutup") + .1, 1.0)
# 02 date + four locks
put(impact(.45), T("1 januari") + F, .7); put(pop(), T("budak bawah") + F, .7); put(pop(), T("tak boleh", 8) + F, .6)
for p in ("tiktok", "facebook", "instagram", "youtube"): put(tick(700), T(p, 10) + F, 1.0); put(impact(.25), T(p, 10) + .05, .5)
# 03 scan
put(pop(), T("bukan semua") + F, .7); put(pop(), T("hari tu") + F, .5)
a, b = T("semak berperingkat"), T("31 mac") + .35
for k in range(24): put(tick(1500 + 40 * (k % 6)), a + (k % 6 + (k // 6) * .12) / 6 * (b - a) + F, .35)
put(ding(), T("31 mac") + .1, .6)
# 04
put(pop(), T("sahkan umur", 20) + F, .6); put(ching(1900), T("baru kau") + F, .55); put(pop(), T("tak payah") + F, .6); put(pop(), T("apaapa") + F, .5)
# 05 message buzz, stamp, IC, own app
for k in range(2): put(tone(1180, .12, .004, .1) * .5 + tone(1570, .12, .004, .1) * .3, T("mesej") + k * .14, .7)
put(pop(), T("klik sini") + F, .5); put(impact(.55), T("jangan klik") + .1, 1.0); put(impact(.35), T("gambar ic") + .14, .7)
put(pop(), T("buka app") + F, .6); put(ding(), T("semak kat") + F, .7)
# 06 memories, soft
put(pop(), T("cuma") + F, .35)
for p in ("kawan", "gambar dia", "kenangan"):
    for k in range(3): put(pop(), T(p, 37) + k * .13 + F, .3)
# 07 gone
for k in range(9): put(tick(1000 - 70 * k), ST["hilang"] + .22 + k * .105, .55)
put(boom(1.5), T("hilang"), .9)
# 08-09
put(ding(), T("malam ni") - .05, .35)
for p in ("gambar dan", "video dia", "dulu"): put(whoosh(.25), T(p, 45) + .02, .25); put(thud(), T(p, 45) + .34, .35)
# 10
put(impact(.45), T("tutup akaun") + F, .8); put(boom(1.6), T("tapi yang"), .35); put(boom(1.6), T("tetap"), .8)
# 11
put(pop(), T("bawah 16", 50) + F, .6); put(pop(), T("tak boleh", 50) + F, .5); put(pop(), T("setuju") + F, .8); put(pop(), T("ke tak") + F, .8)
put(pop(), W[-1][2] + .23, .6); put(ding(), W[-1][2] + .6, .6)

pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", pk)
