#!/usr/bin/env python3
"""Sound bed for ransomware-video (assets/sfx.wav, 48 kHz mono). Every sound sits on something visible; times come from
assets/story.js (VO time)."""
import os, re, json, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = open(os.path.join(ROOT, "assets", "story.js")).read()
def obj(name):
    o = re.search(r"export const " + name + r" = (\{.*?\});", js, re.S).group(1)
    return {k: float(v) for k, v in re.findall(r"(\w+):\s*([\d.]+)", o)}
K = obj("K")
S = [float(x) for x in re.search(r"export const S = \[(.*?)\]", js).group(1).split(",")]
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



n = N; tt = np.arange(n) / SR
drone = sum(np.sin(2 * np.pi * f * tt + k) / k for k, f in enumerate([46, 92, 138, 184], 1))
drone *= (0.6 + 0.4 * np.sin(2 * np.pi * tt / 6)) * env(n, 1.0, 2.5)
put(drone * 0.035, 0, 1)
def sub(t, g=0.8):
    n2 = int(SR); t2 = np.arange(n2) / SR
    put(np.sin(2 * np.pi * (110 * np.exp(-t2 * 3) + 38) * t2) * np.exp(-t2 * 2.4), t, g)
def glitch(t, d=0.3, g=0.5):
    n2 = int(d * SR); x = np.sign(np.sin(2 * np.pi * 180 * np.arange(n2) / SR)) * (rng.random(n2) > 0.4) * env(n2, .002, d * .5)
    put(x * 0.4 + noise(d) * 0.15, t, g)
def lockclick(t, g=0.8):
    put(tone(1900, .03, .001, .025) * .7, t, g); put(tone(900, .05, .001, .045) * .5, t, g)
def beep(t, f=1200, g=0.35): put(tone(f, .09, .003, .06), t, g)
def ticks(a, d, n):
    for i in range(n): put(tick(), a + d * (1 - (1 - i / n) ** 2), 1)

# ---- Lapan Tahun Lari ----
def riser(t_end, d=0.9, g=0.35):
    n = int(d * SR); tt = np.linspace(0, 1, n)
    put(np.sin(2 * np.pi * (300 + 1800 * tt ** 2) * np.arange(n) / SR) * tt ** 2 * 0.5 + lp(noise(d), 3000) * tt ** 3, t_end - d, g)
def bass_hit(t, g=0.7):
    n2 = int(0.6 * SR); t2 = np.arange(n2) / SR
    put(np.sin(2 * np.pi * (90 * np.exp(-t2 * 6) + 45) * t2) * np.exp(-t2 * 5), t, g)
def steps(a, b, rate=5.2, g=0.35):   # cartoon footsteps: soft thumps with a little click
    t = a; i = 0
    while t < b:
        n = int(.07 * SR); tt = np.arange(n) / SR
        put(np.sin(2 * np.pi * (160 - 40 * (i % 2)) * tt) * np.exp(-tt * 45) + lp(noise(.07), 1500) * np.exp(-tt * 60) * .5, t, g)
        t += 1 / rate; i += 1
def flutter(a, b, g=0.18):   # paper bills fluttering
    t = a
    while t < b:
        put(lp(noise(.05), 5000) * env(int(.05 * SR), .002, .04), t, g * (0.6 + 0.4 * rng.random())); t += 0.05 + 0.06 * rng.random()
def slam(t, g=0.9): put(impact(.6), t, g); bass_hit(t, 0.6); glitch(t, 0.12, 0.3)
def cartoon_boing(t, g=0.4):
    n = int(.35 * SR); tt = np.arange(n) / SR
    put(np.sin(2 * np.pi * (300 + 500 * tt / .35 + 30 * np.sin(2 * np.pi * 18 * tt)) * tt) * np.exp(-tt * 7), t, g)
def tear(t, g=0.6):
    put(lp(noise(.35), 7000) * env(int(.35 * SR), .005, .25) * (1 + np.sin(np.arange(int(.35 * SR)) / SR * 2 * np.pi * 70)), t, g)

# hook: glitch + boom, he sprints in, bills flutter
glitch(0.0, 0.5, 0.6); put(impact(.6), 0.02, 0.6); bass_hit(0.02, 0.8)
put(whoosh(.5), 0.0, 0.5); steps(0.1, S[1] + 0.3); flutter(0.15, S[1] + 0.9)
for i in range(9): put(tick(), 0.4 + i * 0.09, 1)          # year counter
# dive behind the globe, question marks
put(whoosh(.8), S[1] + 0.25, 0.5); cartoon_boing(S[1] + 0.55, 0.3)
for i in range(3): put(ping(700 - i * 90), 2.26 + i * 0.2, 0.25)
# whoosh on every cut
for t in S[1:]: put(whoosh(.5), t - 0.25, 0.4)
# pardon: card, stamp
put(pop(), S[2] + 0.2, 0.4); riser(K["trump"], 0.7, 0.25); slam(K["trump"], 0.75)
# wanted: notice slap, scream-ish boing when he panics
put(impact(.4), S[3] + 0.05, 0.5); riser(K["dikehendaki"], 0.6, 0.25); slam(K["dikehendaki"], 0.9); cartoon_boing(K["dikehendaki"] + 0.05, 0.45)
# Malaysia + USA
put(ping(900), K["malaysia"], 0.3); put(ping(1100), K["amerika"], 0.3); put(whoosh(1.2), K["amerika"], 0.35); put(pop(), K["skandal"], 0.4)
# Macau run
steps(K["hilang"] - 0.3, S[6], 5.6, 0.3); flutter(S[5] + 0.2, S[6], 0.14); put(ping(1000), S[5] + 0.2, 0.25)
# Bali: yacht slides in, stamp, he jumps
put(whoosh(.6), S[6], 0.4); riser(K["dirampas1"], 0.6, 0.25); slam(K["dirampas1"], 0.9); cartoon_boing(K["dirampas1"] + 0.1, 0.45)
put(lp(noise(.5), 1200) * env(int(.5 * SR), .01, .4), K["dirampas1"] + 0.7, 0.4)   # splash
# passport tears
put(pop(), S[7] + 0.15, 0.4); tear(K["ditarik"], 0.7); slam(K["ditarik"] + 0.1, 0.7); steps(S[7] + 0.2, S[8], 5.0, 0.2)
# villa + tapes
put(ping(1000), S[8] + 0.1, 0.25); put(whoosh(.4), K["dirampas2"], 0.5); slam(K["dirampas2"] + 0.05, 0.8); put(whoosh(.4), K["mahkamah"], 0.45)
# Shanghai disguise
cartoon_boing(S[9] + 0.3, 0.35); put(ping(1200), K["shanghai"], 0.3); glitch(K["palsu"], 0.2, 0.4); put(pop(), K["china"], 0.5); put(whoosh(.5), K["china"] + 0.3, 0.35)
# money home + counter
flutter(S[10] + 0.2, S[11], 0.2); riser(K["n31"], 0.9, 0.3)
for i in range(20): put(tick(), S[10] + 0.4 + (K["n31"] + 0.3 - S[10] - 0.4) * (1 - (1 - i / 20) ** 2), 1)
bass_hit(K["n31"] + 0.3, 0.7)
# burden bars
for i, tt in enumerate((S[11] + 0.2, S[11] + 0.7)): put(whoosh(.4), tt, 0.3)
riser(K["n20"], 0.7, 0.3); slam(K["n20"], 0.9)
# Najib bars drop, Jho runs
put(impact(.7), K["najib"] + 0.3, 0.8); put(tone(180, .3, .002, .25), K["najib"] + 0.32, 0.4)
steps(K["jho2"] - 0.2, S[13], 6.0, 0.3); slam(K["bebas"], 0.6)
# denial: soft card, highlight sweep
put(pop(), S[13] + 0.1, 0.35); put(whoosh(.5), K["nafikan"], 0.25); steps(S[13] + 0.6, S[14], 6.0, 0.22)
# question
put(impact(.4), S[14] + 0.4, 0.5); steps(S[14] + 0.6, 37.1, 5.4, 0.3); flutter(S[14] + 0.6, 37.1, 0.14)
put(pop(), K["komen"] - 0.1, 0.6); put(ping(1500), K["ya"], 0.35); put(ping(1100), K["tak"], 0.35); put(whoosh(.6), 36.3, 0.5)
pk = np.max(np.abs(out)); out = out / pk * 0.85
with wave.open(os.path.join(ROOT, "assets", "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok", round(DUR, 2), pk)
