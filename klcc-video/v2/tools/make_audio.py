#!/usr/bin/env python3
"""Sound for the KLCC film: no music, every action has its own sound. All effects are synthesised here (no samples); only the voice is a recording.
Output: renders/mix.wav (48 kHz stereo). All times are film seconds; W(x) turns a voice second into a film second."""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{R}/renders", exist_ok=True)
js = open(f"{R}/assets/timing.js").read(); DUR = float(re.search(r"DUR = ([\d.]+)", js)[1]); LEAD = float(re.search(r"LEAD = ([\d.]+)", js)[1])
PAUSES = [tuple(map(float, x)) for x in re.findall(r"\[([\d.]+), (-?[\d.]+)\]", re.search(r"PAUSES = \[(.*?)\];", js)[1])]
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
def curve(p): return np.interp(np.arange(N) / SR, [a for a, _ in p], [b for _, b in p])
W = lambda o: LEAD + o + sum(max(d, min(0, t - o)) if d < 0 else d * (o > t) for t, d in PAUSES)
CUT = {n: 0.0 if t < 0 else round(W(t) * 30) / 30 for n, t in ((a, float(b.replace("-LEAD", "-1"))) for a, b in re.findall(r'\["(\w+)", ([-\w.]+)\]', re.search(r"CUTS = \[(.*?)\]\.map", js)[1]))}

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

def creak(d=1.4, f0=90, f1=150): # steel under load: a slow stick-slip train through metal resonances
    t = T(d); r = np.interp(t, [0, d * .5, d], [16, 38, 20]) * (1 + .25 * np.interp(t, np.linspace(0, d, 12), rng.standard_normal(12))); ph = np.cumsum(r) / SR; im = np.diff(np.floor(ph), prepend=0) * (0.6 + 0.4 * rng.random(len(t))); y = np.zeros(len(t))
    for f, q in ((f0 * 2.1, 14), (f1 * 3.3, 18), (f0 * 7.7, 26), (f1 * 11, 34)): k = T(.2); y += fftconvolve(im, np.sin(2 * np.pi * f * k) * np.exp(-k * q))[:len(t)]
    return fade(y / (np.abs(y).max() + 1e-9), .15, .35)
def slide(d=.5, bright=1.0): # steel shoe on a polished rail
    t = T(d); e = np.sin(np.pi * np.linspace(0, 1, len(t))) ** .8; y = filt(noise(d), 700, 5200 * bright) * .8 + filt(noise(d), 120, 420) * 1.1; y += .25 * np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [520, 760])) / SR); return y * e
def clunk(f=130): y = boom(.5, 70) * .8; c = clang(f * 2.4, .5) * .35; y[:len(c)] += c; k = filt(noise(.05) * np.exp(-T(.05) * 70), 300, 6000); y[:len(k)] += k; return y
def rumble(d): return fade(filt(noise(d), 24, 95), .3, .5) * 3
def stones(d, n): 
    y = np.zeros(int((d + .3) * SR))
    for _ in range(n): f = rng.uniform(500, 2600); k = T(.07); i = int(rng.random() * d * SR); y[i:i + len(k)] += (np.sin(2 * np.pi * f * k) * .5 + filt(noise(.07), 400, 5000)[:len(k)]) * np.exp(-k * rng.uniform(55, 120)) * rng.uniform(.15, 1) ** 2
    return y
def drill(d): t = T(d); y = filt(noise(d), 60, 900) * (1 + .6 * np.sin(2 * np.pi * 11 * t)) + .5 * sum(np.sin(2 * np.pi * 47 * k * t + k) / k for k in (1, 2, 3, 5)); return fade(y, .15, .25)
def gust(d): t = np.linspace(0, 1, int(d * SR)); return (filt(noise(d), 160, 700) + .5 * filt(noise(d), 700, 2400) * t) * np.sin(np.pi * t) ** 1.4
def step(): k = T(.09); return (filt(noise(.09), 90, 1300)[:len(k)]) * np.exp(-k * 55)
def bell(d=.5): t = T(d); return (np.sign(np.sin(2 * np.pi * 9 * t)) * .5 + .5) * sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1250, 1), (2510, .5), (3790, .3)))
# beds: city and site by day, wind when it blows, a hollow low room under the ground, almost nothing at the question
C = CUT; E = 0.06
def bed(segs): # [(from, to, gain)]
    p = [(0, 0)]; 
    for a, b, g in segs: p += [(max(0, a - E), 0), (a, g), (b - E, g), (b, 0)]
    return curve(sorted(p))
def st(lo, hi): return np.stack([filt(noise(DUR), lo, hi)[:N] for _ in (0, 1)])
air = st(70, 520); hiss = st(1200, 6500); low = st(28, 110); wnd = st(170, 620) * (1 + .5 * np.sin(2 * np.pi * .43 * T(DUR)[:N]))
amb += air * bed([(0, C["2"], .8), (C["3a"], C["3b"], .9), (C["4"], C["5a"], .5), (C["6"], C["7"], .6), (C["9a"], C["11"], .9), (C["12"], C["13"], .7), (C["15a"], C["18"], .5), (C["19"], DUR, .55)]) * .045
amb += hiss * bed([(0, C["2"], .5), (C["3a"], C["3b"], .6), (C["9b"], C["11"], .5), (C["12"], C["13"], .4), (C["17"], C["18"], .4)]) * .010
amb += wnd * bed([(C["2"], C["3a"], 1), (C["3b"], C["4"], .7), (C["12"], C["13"], .3), (C["13"], C["14"], 1), (C["15a"], C["17"], .25)]) * .075
amb += low * bed([(C["4"], C["5a"], .5), (C["5a"], C["6"], 1), (C["7"], C["9a"], 1.1), (C["14"], C["15a"], .25)]) * .10
# 1: slabs landing faster and faster
t = 0.0; g = .55
while t < C["2"] - .1: put(fx, clunk(120 + 60 * rng.random()), t, .34, rng.uniform(-.4, .4)); t += np.interp(t, [0, .9, 1.9, 3.2], [.26, .105, .085, .22])
put(fx, hit(2.0), 0.02, .5); put(fx, whoosh(1.6, 200, 2600, .6), .35, .3)
# 2: wind takes the tower
put(fx, whoosh(.5), C["2"] - .3, .35); put(fx, hit(1.6), C["2"], .3)
for t, g, p in ((C["2"] + .2, .55, -.5), (C["2"] + 2.1, .6, .5)): put(fx, gust(2.2), t, g, p)
put(fx, creak(1.7, 70, 120), C["2"] + .8, .42, -.2); put(fx, creak(1.6, 62, 105), C["2"] + 2.6, .46, .2)
# 3: wet concrete into the form
put(fx, clang(260, .9), C["3a"] + .05, .18, .3); pour = filt(noise(2.2), 180, 2400) * (1 + .7 * np.interp(T(2.2), np.linspace(0, 2.2, 60), rng.standard_normal(60))); put(fx, fade(pour, .12, .1), C["3a"] + .2, .20, .25)
for t in np.arange(C["3a"] + .3, C["3b"] - .1, .11): put(fx, step(), t + rng.random() * .05, .22 * rng.random(), .25)
put(fx, clunk(90), C["3b"], .75); put(fx, gust(1.1), C["3b"] + .05, .3)
# 4: the weight lands
B = W(12.42); put(fx, boom(1.3, 44)[::-1], B - 1.3, .3); put(fx, hit(2.8), B, 1.25); put(fx, rumble(1.7), B, .5); put(fx, stones(1.3, 90), B + .08, .5)
for i in range(7): put(fx, filt(noise(.05), 900, 7000) * np.exp(-T(.05) * 60), B + .1 + i * .09 + rng.random() * .03, .45, rng.uniform(-.7, .7))
# 5: down through the ground, stones into the holes
put(fx, whoosh(1.7, 120, 1500, .6), C["5a"], .45); put(fx, stones(1.6, 60), W(15.9), .45, .5); put(fx, creak(1.3, 60, 95), W(17.0), .5); put(fx, rumble(2.0), C["5b"], .7); put(fx, stones(1.9, 130), C["5b"], .55, .3)
# 6: the whole tower dragged 60 m
drag = filt(noise(2.3), 50, 1300) * (1 + .5 * np.sin(2 * np.pi * 7 * T(2.3))); put(fx, fade(drag, .4, .12), C["6"] + .35, .42); put(fx, creak(1.6, 80, 130), C["6"] + .7, .25); put(fx, hit(2), C["6"] + 2.55, .8); put(fx, stones(.6, 40), C["6"] + 2.6, .35)
# 7: a long fall into the deep
put(fx, whoosh(2.7, 90, 1000, .55), C["7"], .5); put(fx, boom(3, 34), C["7"] + 2.65, .7); put(fx, clunk(60), C["7"] + 2.65, .5)
for t in (1.1, 1.75, 2.2): put(fx, np.sin(2 * np.pi * np.interp(T(.09), [0, .09], [900, 1700]) * T(.09)) * np.exp(-T(.09) * 45), C["7"] + t, .12, rng.uniform(-.6, .6))
# 8: piles
put(fx, drill(3.6), C["8"] + .15, .17)
for i, t in enumerate(np.linspace(C["8"] + .3, C["9a"] - .7, 13)): put(fx, pile(), t, .32, rng.uniform(-.6, .6))
put(fx, hit(2), C["9a"] - .45, .7); put(fx, whoosh(.9, 150, 2200), C["9a"] - .3, .3)
# 9: the clock starts
for i, t in enumerate(np.arange(W(31.0), C["10a"], .25)): put(fx, tick(1500 if i % 2 else 2100), t, .3, -.2 if i % 2 else .2)
put(fx, motor(4.2), C["9b"], .07); put(fx, clunk(110), C["9b"] + 1.6, .35, .5); put(fx, clunk(110), C["9b"] + 2.5, .35, .5)
# 10: the race
put(fx, horn(1.0, 180), C["10a"] + .1, .12, -.4); put(fx, horn(1.0, 226), W(37.4), .12, .5)
t = C["10a"] + .5; i = 0
while t < C["11"] - .15: put(fx, clunk(150 if i % 2 else 210) if i % 3 else clang(330 if i % 2 else 440, .5), t, .27, -.8 if i % 2 else .8); t += np.interp(t, [C["10a"], C["10b"], C["11"]], [.24, .15, .08]); i += 1
put(fx, whoosh(3.2, 200, 3200, .9), C["10b"] + .4, .4); put(fx, hit(1.6), C["11"], .7)
# 11: alarm, feet, then the edge
for t in np.arange(C["11"] + .1, C["12"] - 1.1, .87): put(fx, bell(.42), t, .055)
for i in range(120): t = rng.random() ** 1.3 * 2.7; put(fx, step(), C["11"] + t, .32 * rng.random() * (1 - t / 3.2), rng.uniform(-.8, .8))
put(fx, boom(1.8, 40), W(41.6), .4)
# 12: strand jacks, then home
L = W(45.32); put(fx, motor(L - C["12"]), C["12"], .11)
for t in np.arange(C["12"] + .1, L - .1, .21): put(fx, clang(620, .25), t, .06, rng.choice([-.5, .5]))
put(fx, creak(1.4, 110, 170), C["12"] + .5, .2); put(fx, hit(2.4), L, 1.0); put(fx, clang(190, 1.8), L, .35); put(fx, clunk(100), L + .75, .5)
# 13: left goes there, right goes here
put(fx, gust(1.6), W(47.4), .55, -.8); put(fx, creak(1.4, 70, 110), W(47.7), .55, -.85); put(fx, gust(1.6), W(48.8), .55, .8); put(fx, creak(1.5, 84, 132), W(49.0), .55, .85)
# 14: near silence, one small creak
put(fx, creak(1.0, 150, 230), W(52.75), .26)
# 15: the drawer
put(fx, creak(1.2, 120, 180), C["15a"] + .5, .16); put(fx, slide(1.35, .8), C["15b"] + .25, .30); put(fx, slide(1.35, .9), C["15b"] + 1.65, .30)
for a, d, br in ((58.7, .42, 1.1), (59.24, .42, .8), (59.9, .32, 1.1), (60.3, .4, .8)): put(fx, slide(d, br), W(a), .62); put(fx, clunk(170 if br > 1 else 120), W(a) + d - .03, .6)
# 16: the knee
for a in (.3, 1.65): put(fx, creak(1.1, 130, 190), C["16"] + a, .2)
for a in (.26, 1.63, 2.95): put(fx, clunk(230), C["16"] + a, .2)
# 17: panels run up, then the reveal
R0 = W(65.12); n0 = 34
for i in range(n0): put(fx, tick(1700 + 38 * i) + .6 * filt(noise(.03), 3000, 9000)[:int(.03 * SR)], C["17"] + (R0 - C["17"]) * (i / n0) ** .8, .22 + .004 * i, np.sin(i * .9) * .6)
put(fx, whoosh(1.0, 250, 4500, .85), R0 - .85, .5); put(fx, hit(3.2), R0, 1.15); put(fx, clang(520, 2.4), R0, .16); put(fx, clang(784, 2.4), R0 + .02, .10)
# 18: one knock, then nothing
put(fx, clunk(80), C["18"], 1.0)
# 19: the lights come on, thousands of feet stop together
for i, t in enumerate((.05, .2, .33, .48, .62)): put(fx, clunk(140 + 30 * i), C["19"] + t, .42, (-.7, .7, -.35, .35, 0)[i])
for i in range(260): t = rng.random() * 1.15; put(fx, step(), C["19"] + .1 + t, .3 * rng.random(), rng.uniform(-.95, .95))
for i in range(90): put(fx, step(), W(68.05) + rng.random() * .05, .55 * rng.random(), rng.uniform(-.95, .95))
put(fx, hit(3), W(68.05), .8)

ir = np.stack([filt(noise(2.4), 200, 5200) * np.exp(-T(2.4) * 2.6) for _ in range(2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
wet = lambda x: np.stack([fftconvolve(x[c], ir[c])[:N] for c in (0, 1)])
fx = fx + .15 * wet(fx)
with wave.open(f"{R}/assets/voiceover.wav") as f: v = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(float) / 32768; vr = f.getframerate(); assert f.getnchannels() == 1
v = resample_poly(v, SR, vr); v = filt(v, 75); v = v + .22 * filt(v, 3000); parts, last = [np.zeros(int(LEAD * SR))], 0
for t, d in PAUSES: i = int(t * SR); parts += [fade(v[last:i], .004, .004), np.zeros(int(max(0, d) * SR))]; last = i + int(max(0, -d) * SR)
vo = np.concatenate(parts + [v[last:]]); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
env = np.sqrt(fftconvolve(vo ** 2, np.ones(int(.03 * SR)) / (.03 * SR), "same").clip(0)); g = np.where(env > .12, (.12 / env.clip(1e-6)) ** .35, 1); vo *= fftconvolve(g, np.ones(480) / 480, "same") # gentle compression
sp = np.sqrt((vo ** 2)[env > .02].mean()); vo *= .15 / sp
k = np.ones(int(.2 * SR)) / int(.2 * SR); talk = fftconvolve((env > .012).astype(float), k, "same").clip(0, 1); duck = 1 - .45 * talk
S = fx * .42 + amb; S *= curve([(0, 1), (C["14"], 1), (DUR - .7, 1), (DUR, 0)])
# complete silence under "Tak." after the knock
S *= curve([(0, 1), (C["18"] + .28, 1), (C["18"] + .5, 0), (C["19"] - .02, 0), (C["19"], 1), (DUR, 1)])
mix = S * duck + vo; mix = np.stack([filt(m, 28) for m in mix])
raw = f"{R}/renders/raw.wav"
def save(p, y):
    with wave.open(p, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1).T * 32767).astype("<i2").tobytes())
def lufs(p): return [float(re.findall(k, subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr)[-1]) for k in (r"I:\s+(-?[\d.]+) LUFS", r"Peak:\s+(-?[\d.]+) dBFS")]
peak = np.abs(mix).max(); save(raw, mix / peak * .9); L = lufs(raw)[0]; gain = 10 ** ((-14 - L) / 20) * .9 / peak
for _ in range(3): # set level, then a soft limiter; repeat until the loudness lands on -14
    y = mix * gain; pk = np.maximum(np.abs(y[0]), np.abs(y[1])); from scipy.ndimage import maximum_filter1d as mx, uniform_filter1d as uf; G = np.minimum(1, .8 / mx(pk, 481).clip(1e-6)); y = y * uf(G, 481); save(f"{R}/renders/mix.wav", y); L, P = lufs(f"{R}/renders/mix.wav"); print("LUFS", L, "peak", P); gain *= 10 ** ((-14 - L) / 20)
for n, y in (("fx", S * duck), ("voice", np.stack([vo, vo]))): r = [20 * np.log10(np.sqrt((y[:, int(t * SR):int((t + 4) * SR)] ** 2).mean()) + 1e-9) for t in range(0, int(DUR) - 3, 4)]; print(n.ljust(6), " ".join(f"{x:4.0f}" for x in r))
