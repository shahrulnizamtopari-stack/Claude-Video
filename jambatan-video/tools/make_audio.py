#!/usr/bin/env python3
"""Music, sound effects and final mix for the KT drawbridge film. Everything is synthesised here (no samples, no copyright);
only the voice is a recording. Output: renders/mix.wav (48 kHz stereo). All times are film seconds."""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); DUR = float(re.search(r"DUR = ([\d.]+)", js)[1]); LEAD = float(re.search(r"LEAD = ([\d.]+)", js)[1])
PAUSES = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), ([\d.]+)\]", re.search(r"PAUSES = \[(.*?)\];", js)[1])]
SR = 48000; N = int(SR * DUR); rng = np.random.default_rng(7)
def bus(): return np.zeros((2, N))
def put(b, y, t, g=1.0, pan=0.0):
    i = int(t * SR); s = max(0, -i); i = max(0, i); j = min(N, i + len(y) - s)
    if j <= i: return
    a = (pan + 1) * np.pi / 4; seg = y[s:s + j - i] * g; b[0, i:j] += seg * np.cos(a) * 1.414; b[1, i:j] += seg * np.sin(a) * 1.414
def T(d): return np.arange(int(d * SR)) / SR
def filt(y, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], "band", fs=SR, output="sos")
    elif lo: s = butter(o, lo, "high", fs=SR, output="sos")
    else: s = butter(o, hi, "low", fs=SR, output="sos")
    return sosfilt(s, y)
def noise(d): return rng.standard_normal(int(d * SR))
def fade(y, a, r):
    y = y.copy(); a = min(len(y), int(a * SR)); r = min(len(y), int(r * SR))
    if a: y[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if r: y[-r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return y
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def curve(p): return np.interp(np.arange(N) / SR, [a for a, _ in p], [b for _, b in p])

# ---------- music: B minor to D major, 88 BPM ----------
BEAT = 60 / 88; BAR = 4 * BEAT; pad, bell, bass, drum, arp = bus(), bus(), bus(), bus(), bus()
def padnote(m, d):
    t = T(d); y = np.zeros(len(t))
    for det in (-0.0035, 0.0, 0.004):
        for k in range(1, 9): y += np.sin(2 * np.pi * hz(m) * k * (1 + det) * t + rng.random() * 6) / k ** 1.55
    return fade(y, 1.1, 1.3)
def gong(m, d=2.6, br=1.0): # bronze kettle: inharmonic partials, a nod to the gamelan of Terengganu
    t = T(d); f = hz(m); y = np.zeros(len(t))
    for r, a, q in ((1, 1, 1.7), (2.01, .5, 2.6), (2.74, .33 * br, 4.2), (3.9, .2 * br, 6), (5.3, .12 * br, 9)): y += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q)
    return y * np.minimum(1, t / 0.003)
def pluck(m, d=0.5):
    t = T(d); return sum(np.sin(2 * np.pi * hz(m) * k * t) / k ** 1.3 * np.exp(-t * (6 + 3 * k)) for k in range(1, 6)) * np.minimum(1, t / 0.003)
def taiko(f=46, d=1.3, n=0.5):
    t = T(d); y = np.sin(2 * np.pi * (f * t + 2.4 * (1 - np.exp(-t * 22)))) * np.exp(-t * 4.2); k = int(0.06 * SR); y[:k] += filt(noise(0.06), None, 1800)[:k] * np.linspace(n, 0, k) * 2; return y
# chapters: energy of each layer
A = lambda t: next(v for e, v in [(10.2, "hook"), (18.2, "calm"), (29.2, "build"), (43.0, "climb"), (51.0, "leaf"), (60.7, "late"), (73.2, "open"), (999, "end")] if t < e)
LV = dict(hook=(.8, .7, .5, .6, .5), calm=(.75, .8, 0, 0, 0), build=(.8, .6, .7, .55, .35), climb=(.9, .7, 1, 1, .8), leaf=(1, .55, .9, .75, 1), late=(.75, .6, .3, .25, .25), open=(1.05, 1, 1, 1.05, .9), end=(1, 1, .5, .35, .3))
CH = [(47, [59, 62, 66]), (43, [59, 62, 67]), (50, [57, 62, 66]), (45, [57, 61, 64])]; MEL = [[78, None, 74, 76], [79, None, 78, 74], [81, None, 78, 76], [76, 73, None, 69]]
START = 60.75 - 22 * BAR # a bar line falls exactly on "1 Ogos 2019"
START -= np.ceil(START / BAR) * BAR if START > 0 else 0
b = 0
while START + b * BAR < DUR:
    t0 = START + b * BAR; c = (b - round((60.75 - START) / BAR) + 2) % 4; root, tri = CH[c]; a = LV[A(max(0, t0 + .05))]
    for i, m in enumerate(tri + [tri[0] + 12]): put(pad, padnote(m, BAR + 1.1), t0, .036 * a[0], (-.6, .2, .6, -.2)[i])
    put(pad, padnote(root - 12, BAR + .8), t0, .055 * a[0])
    for i in range(4):
        t = t0 + i * BEAT; a = LV[A(max(0, t))]
        if MEL[c][i] and a[1]: put(bell, gong(MEL[c][i] - (12 if b % 2 else 0)), t, .085 * a[1], (-.4, 0, .4, .1)[i])
        if a[3] and i in (0, 2): put(drum, taiko(50 if i == 0 else 60), t, .34 * a[3] * (1 if i == 0 else .6))
        if a[3] > .7: put(drum, taiko(82, .5, .9), t + BEAT * .75, .1 * a[3], .35)
        for h in range(2):
            if a[2]:
                tt = T(BEAT / 2 * .95); y = sum(np.sin(2 * np.pi * hz(root - 12 + (12 if (i * 2 + h) % 8 == 7 else 0)) * k * tt) / k for k in range(1, 6)) * np.exp(-tt * 6); put(bass, fade(y, .004, .03), t + h * BEAT / 2, .13 * a[2])
            if a[3] >= .5: put(drum, filt(noise(.05), 6500) * np.exp(-T(.05) * 80), t + h * BEAT / 2, .045 * a[3], .3 if h else -.3)
        for s in range(4):
            if a[4]: put(arp, pluck(tri[(0, 1, 2, 1, 2, 0, 1, 2)[(i * 4 + s) % 8]] + (24 if s % 4 == 2 else 12)), t + s * BEAT / 4, .052 * a[4], np.sin(i * 4 + s) * .7)
    b += 1
music = pad + bell + bass + drum + arp
music *= curve([(0, .0), (.25, .9), (6.5, .95), (6.62, .28), (10.1, .3), (10.3, .9), (50.4, 1), (50.6, .45), (51.0, 1), (60.2, .85), (60.7, 1.1), (73, 1.1), (80, 1.12), (82.6, .9), (DUR, 0)])

# ---------- effects ----------
fx, amb = bus(), bus()
def whoosh(d=.7, lo=300, hi=3500, pk=.55):
    y = noise(d); t = np.linspace(0, 1, len(y)); lowp = filt(y, lo, hi * .35); high = filt(y, hi * .3, hi); e = np.where(t < pk, (t / pk) ** 2.2, ((1 - t) / (1 - pk)) ** 1.8); return (lowp * (1 - t * .5) + high * t) * e
def boom(d=2.4, f=36): t = T(d); return np.sin(2 * np.pi * (f * t + 3.2 * (1 - np.exp(-t * 9)))) * np.exp(-t * 1.9) * np.minimum(1, t / .003)
def hit(d=1.6): y = boom(d, 42); n = noise(.25) * np.exp(-T(.25) * 24); y[:len(n)] += filt(n, 150, 5000) * .7; return y
def clang(f=310, d=1.3): t = T(d); return sum(a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * q) for r, a, q in ((1, 1, 5), (1.52, .8, 6), (2.31, .6, 8), (3.17, .45, 11), (4.6, .3, 16))) * np.minimum(1, t / .001)
def pile(): y = np.zeros(int(1.2 * SR)); k = filt(noise(.09) * np.exp(-T(.09) * 50), 200, 4500); y[:len(k)] += k * 1.3; c = clang(240 + rng.random() * 40, 1.0) * .38; y[:len(c)] += c; h = boom(1.0, 55) * .8; y[:len(h)] += h; return y
def tick(f=2300): t = T(.03); return np.sin(2 * np.pi * f * t) * np.exp(-t * 190)
def horn(d=2.6, f=98): t = T(d); y = sum(np.sin(2 * np.pi * f * k * m * t + k) / k ** .9 for k in range(1, 9) for m in (1, 1.26)); return fade(filt(y, None, 1300), .22, .7)
def motor(d): t = T(d); w = 1 + .012 * np.sin(2 * np.pi * .9 * t); y = sum(np.sin(2 * np.pi * np.cumsum(f * w) / SR) * a for f, a in ((58, 1), (116, .6), (174, .35), (418, .14), (836, .06))); return fade(y + filt(noise(d), 300, 1500) * .35, .7, .6)
def gull(): d = .32; t = T(d); f = 1500 + 900 * np.sin(np.pi * t / d) ** 1.5; return fade(sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k ** 1.4 for k in (1, 2, 3)), .03, .12)
def count(t, d, n=16):
    for i in range(n): put(fx, tick(1900 + 40 * i), t + d * (1 - (1 - i / n) ** .4), .05, .1)
# harbour bed
sea = filt(noise(DUR), 120, 900) * (1 + .45 * np.sin(2 * np.pi * .13 * T(DUR)) * np.sin(2 * np.pi * .37 * T(DUR))) ; sea2 = filt(noise(DUR), 120, 1100) * (1 + .4 * np.sin(2 * np.pi * .17 * T(DUR) + 1)); lv = curve([(0, .8), (6.5, .8), (6.7, .15), (10, .2), (10.6, 1.2), (18, 1.2), (24, .7), (43, .5), (60, .6), (63, .3), (69, .9), (80, .8), (DUR, .3)]); amb[0] += sea[:N] * lv * .055; amb[1] += sea2[:N] * lv * .055
wind = filt(noise(DUR), 180, 520)[:N] * curve([(0, 0), (33, 0), (37, 1), (42, 1), (45, .4), (62, .2), (66, .8), (69, 0), (DUR, 0)]) * .05; amb += wind
for t, p in ((1.4, -.6), (1.85, -.5), (11.0, .5), (11.4, .6), (12.4, -.2), (17.0, .4), (71.8, -.5), (72.2, -.4), (80.9, .4), (81.3, .5)): put(amb, gull(), t, .045, p)
put(fx, motor(3.0), 0.0, .035); put(fx, horn(2.2), .15, .035, .3)
put(fx, whoosh(.6), 2.55, .5); put(fx, hit(2.2), 3.02, .75)                     # big title
for i in range(26): put(fx, filt(noise(.035), 900 + rng.random() * 3000, 9000) * np.exp(-T(.035) * 40), 6.5 + i * .025 + rng.random() * .012, .3 * (1 - i / 40), rng.uniform(-.9, .9)) # slices
rw = T(3.6); sp = np.interp(rw, [0, .9, 2.6, 3.6], [.3, 1, 1, .2]); put(fx, fade(np.sin(2 * np.pi * np.cumsum(300 + 1100 * sp + 260 * np.sin(2 * np.pi * np.cumsum(5 + 16 * sp) / SR)) / SR) * .3 + filt(noise(3.6), 700, 5200) * sp * .5, .25, .3), 6.6, .1)
put(fx, boom(3.4, 40)[::-1], 6.75, .5); put(fx, hit(2.4), 10.2, .6)
bt = np.zeros(int(4.6 * SR)); k = 0.0
while k < 4.5: p = filt(noise(.07) * np.exp(-T(.07) * 45), 70, 700); i = int(k * SR); bt[i:i + len(p)] += p[:len(bt) - i]; k += .088 + rng.random() * .006
put(amb, bt * np.interp(np.arange(len(bt)) / SR, [0, 2, 3.4, 4.6], [.15, .8, 1, .1]), 13.1, .55, .2)
for t in np.arange(18.85, 24.3, BEAT): put(fx, pile(), t, .22 if t < 19.1 or t > 22.6 else .13, rng.uniform(-.4, .4))
put(fx, fade(filt(noise(3.4), 90, 700), .6, 1), 25.4, .16)
for t, g in ((29.45, .5), (30.4, .55), (32.0, .3)): put(fx, whoosh(.7, 200, 2600), t - .4, .32); put(fx, hit(1.4), t, g * .7)
put(fx, whoosh(.9), 32.3, .5); put(fx, hit(2.6), 33.02, .85)                     # Ppak!
for t in (34.9, 35.8, 36.9, 38.1, 40.4, 41.2, 42.2): put(fx, clang(rng.uniform(420, 760), .9), t, .035, rng.uniform(-.8, .8))
put(fx, whoosh(1.4, 200, 2200, .7), 38.9, .22); put(fx, hit(1.2), 42.6, .3)
put(fx, motor(7.5), 43.5, .06); put(fx, whoosh(1.6, 150, 1800, .85), 49.4, .35); put(fx, hit(3), 51.0, 1.0); put(fx, clang(150, 2.2), 51.0, .3) # leaves meet
for i, t in enumerate(np.arange(53.6, 60.3, BEAT / 2)): put(fx, tick(1500 if i % 2 else 2000), t, .11, -.2 if i % 2 else .2)
put(fx, boom(1.9, 40)[::-1], 58.85, .45); put(fx, hit(2.8), 60.75, .8)
for t, p in ((63.2, -1), (64.3, 1), (65.3, -1), (66.6, 1), (67.4, -1)):
    y = filt(noise(1.5), 180, 1500) * np.sin(np.pi * np.linspace(0, 1, int(1.5 * SR))) ** 3; put(amb, y, t - .7, .1, p * .7)
put(fx, whoosh(1.1, 200, 2500), 65.4, .25); put(fx, horn(3.0, 82), 68.7, .1, -.2); put(fx, motor(4.4), 69.0, .05); put(fx, whoosh(1.6, 150, 1800, .6), 77.2, .18); put(fx, hit(3), 80.55, .3)
W = lambda o: LEAD + o + sum(d for t, d in PAUSES if o > t)
for v, d, n in ((19.15, 1, 18), (24.95, 1, 14), (32.0, .8, 12), (34.2, 1, 16), (46.7, 1, 14), (62.2, 1, 18), (65.3, 1, 12)): count(W(v), d, n)

# ---------- space: one soft hall ----------
ir = np.stack([filt(noise(2.4), 200, 5200) * np.exp(-T(2.4) * 2.6) for _ in range(2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
wet = lambda x: np.stack([fftconvolve(x[c], ir[c])[:N] for c in (0, 1)])
music = music + .3 * wet(pad + bell * 1.6 + arp + drum * .4) * (np.abs(curve([(0, 1), (80, 1), (DUR, 0)]))); fx = fx + .16 * wet(fx)
# ---------- voice: only silence is added, never stretched ----------
with wave.open(f"{R}/assets/voiceover.wav") as f: v = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(float) / 32768; vr = f.getframerate(); assert f.getnchannels() == 1
v = resample_poly(v, SR, vr); v = filt(v, 75); v = v + .22 * filt(v, 3000); parts, last = [np.zeros(int(LEAD * SR))], 0
for t, d in PAUSES: i = int(t * SR); parts += [fade(v[last:i], .004, .004), np.zeros(int(d * SR))]; last = i
vo = np.concatenate(parts + [v[last:]]); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
env = np.sqrt(fftconvolve(vo ** 2, np.ones(int(.03 * SR)) / (.03 * SR), "same").clip(0)); g = np.where(env > .12, (.12 / env.clip(1e-6)) ** .35, 1); vo *= fftconvolve(g, np.ones(480) / 480, "same") # gentle compression
sp = np.sqrt((vo ** 2)[env > .02].mean()); vo *= .135 / sp
k = np.ones(int(.28 * SR)) / int(.28 * SR); talk = fftconvolve((env > .012).astype(float), k, "same").clip(0, 1); duck = 1 - .52 * talk; duckfx = 1 - .3 * talk
music *= .085 / np.sqrt((music ** 2).mean()); mix = music * duck + (fx * .5 + amb) * duckfx + vo
mix = np.stack([filt(m, 28) for m in mix]); np.save("/dev/null", 0) if False else None
raw = f"{R}/renders/raw.wav"
def save(p, y):
    with wave.open(p, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1).T * 32767).astype("<i2").tobytes())
def lufs(p): return [float(re.findall(k, subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1]) for k in (r"I:\s+(-?[\d.]+) LUFS", r"Peak:\s+(-?[\d.]+) dBFS")]
peak = np.abs(mix).max(); save(raw, mix / peak * .9); L = lufs(raw)[0]; gain = 10 ** ((-14 - L) / 20) * .9 / peak
for _ in range(3): # set level, then a soft limiter; repeat until the loudness lands on -14
    y = mix * gain; pk = np.maximum(np.abs(y[0]), np.abs(y[1])); from scipy.ndimage import maximum_filter1d as mx, uniform_filter1d as uf; G = np.minimum(1, .8 / mx(pk, 481).clip(1e-6)); y = y * uf(G, 481); save(f"{R}/renders/mix.wav", y); L, P = lufs(f"{R}/renders/mix.wav"); print("LUFS", L, "peak", P); gain *= 10 ** ((-14 - L) / 20)
for n, y in (("music", music * duck), ("fx", (fx * .5 + amb) * duckfx), ("voice", np.stack([vo, vo]))): r = [20 * np.log10(np.sqrt((y[:, int(t * SR):int((t + 5) * SR)] ** 2).mean()) + 1e-9) for t in range(0, int(DUR) - 4, 5)]; print(n.ljust(6), " ".join(f"{x:4.0f}" for x in r))
