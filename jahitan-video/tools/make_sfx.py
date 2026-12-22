"""Original sound bed for the 15 s preview: pulse, drone, foley. python3 tools/make_sfx.py out.wav"""
import sys, wave, numpy as np
SR, D = 48000, 15.0; N = int(SR * D); rng = np.random.default_rng(4); mix = np.zeros((N, 2))
def t_(d): return np.arange(int(SR * d)) / SR
def add(x, at, g=1.0, pan=0.0):
    i = int(at * SR); j = 0
    if i < 0: j, i = -i, 0
    x = x[j:j + N - i]; l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    mix[i:i + len(x), 0] += x * g * l * 1.41; mix[i:i + len(x), 1] += x * g * r * 1.41
def band(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); m = 1 / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6); return np.fft.irfft(F * np.sqrt(m), len(x))
def noise(d, lo, hi): x = band(rng.standard_normal(int(SR * d)), lo, hi); return x / np.abs(x).max()
def env(d, a, p=2.0): t = t_(d); return np.minimum(t / a, 1) * (1 - t / d) ** p
def whoosh(d, lo, hi): t = t_(d) / d; return noise(d, lo, hi) * np.sin(np.pi * t ** 1.5) ** 2
def heart(g):
    t = t_(.34); return g * np.sin(2 * np.pi * (46 * t + 3.2 * (1 - np.exp(-t * 26)))) * np.exp(-t * 15)
def boom(d=1.6): t = t_(d); return np.sin(2 * np.pi * (36 * t + 5 * (1 - np.exp(-t * 9)))) * np.exp(-t * 3.2)
def bell(f, d=1.8): t = t_(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in [(1, 1, 2.6), (2.01, .45, 4), (3.02, .2, 6), (5.4, .08, 9)])
def tick(f=2400): t = t_(.05); return np.sin(2 * np.pi * f * t) * np.exp(-t * 130) + .5 * noise(.05, 2000, 9000) * np.exp(-t * 200)
# music: dark minor pad resolving to major once the body starts healing, plus a soft pulse
def pad(fs, a, b, g, att=.8):
    d = b - a; t = t_(d); x = np.zeros(len(t))
    for f in fs:
        for det in (-.0035, 0, .004):
            for h, w in ((1, 1), (2, .34), (3, .16), (4, .07)): x += w * np.sin(2 * np.pi * f * h * (1 + det) * t + rng.uniform(0, 6.28))
    x *= np.minimum(t / att, 1) * np.minimum((d - t) / .9, 1) * (1 + .18 * np.sin(2 * np.pi * .5 * t)); add(x / len(fs) / 4, a, g, 0)
pad([55, 82.4, 110, 130.8], 0, 5.0, .20, .05); pad([43.65, 87.3, 130.8, 164.8], 4.3, 9.3, .20); pad([49, 98, 146.8, 185], 8.5, 11.6, .20); pad([65.4, 130.8, 196, 246.9, 329.6], 10.9, 15, .24, .9)
for i in range(17):
    at = .1 + i * .873
    if at < 11: add(heart(1), at, .50); add(heart(.7), at + .23, .40)
for i in range(60): # eighth-note pulse
    at = 2.2 + i * .218
    if at < 14.2: t = t_(.2); f = [110, 110, 164.8, 110][i % 4] * (1.0 if at < 10.9 else 1.189); add(np.sin(2 * np.pi * f * t) * np.exp(-t * 26) + .25 * noise(.2, 3000, 9000) * np.exp(-t * 90), at, .10 + .05 * min(1, (at - 2) / 7), .3 * (-1) ** i)
# foley
add(boom(), 0, .55); add(whoosh(1.9, 180, 1400), 1.2, .28); add(boom(1.2), 2.75, .30)
for k, at in enumerate((3.2, 3.4, 3.6)): add(tick(1700 + 250 * k), at, .20, .5)
add(whoosh(.9, 900, 6000), 4.3, .24, -.5)
for f, g in ((3120, .5), (4710, .35), (6890, .2)): t = t_(1.1); add(np.sin(2 * np.pi * f * t) * np.exp(-t * 5) * np.minimum(t / .02, 1), 4.75, .10 * g * 2, -.4)  # steel ring
for at, p in ((5.43, -.6), (6.05, -.1), (6.35, .1), (6.75, .6)): # through skin: pop and soft tear
    t = t_(.14); add(np.sin(2 * np.pi * (150 * t - 260 * t * t)) * np.exp(-t * 34) + .35 * noise(.14, 500, 3000) * np.exp(-t * 45), at, .55, p)
add(noise(1.9, 1500, 5200) * env(1.9, .3, 1.2) * (.6 + .4 * np.sin(2 * np.pi * 34 * t_(1.9))), 5.5, .075)  # thread drag
add(tick(3600), 8.13, .5, .3); add(tick(2900), 8.19, .6, .3); add(whoosh(.6, 700, 7000), 8.05, .30, -.2)  # snip, needle leaves
t = t_(.8); add(np.sin(2 * np.pi * (240 * t + 330 * t * t)) * t / .8 * .35 + noise(.8, 1200, 6000) * (t / .8) ** 2 * (.5 + .5 * np.sin(2 * np.pi * 46 * t)), 8.72, .16)  # pull tight
add(boom(1.5), 9.45, .62)
for k, at in enumerate((9.42, 9.62, 9.88, 10.14, 10.4)): # five knots, rising
    add(tick(1500), at, .34, -.35); add(bell([392, 440, 493.9, 587.3, 659.3][k], .8), at, .085, -.3 + .15 * k)
add(whoosh(1.3, 200, 1800), 10.5, .28)
for k in range(26): add(bell([1046.5, 1318.5, 1568, 1975.5, 2093][rng.integers(5)], .9), 11.3 + k * .085 + rng.uniform(0, .04), .020 + .012 * rng.random(), rng.uniform(-.8, .8))
add(whoosh(1.6, 200, 2600), 12.75, .26); add(boom(1.6), 13.8, .45); add(bell(523.25, 1.5), 13.8, .12); add(bell(784, 1.3), 13.86, .07, .3)
# small stereo room
F = np.fft.rfft(mix, 2 * N, axis=0); ir = rng.standard_normal((int(SR * 1.3), 2)) * np.exp(-np.arange(int(SR * 1.3)) / SR * 5.5)[:, None]; ir = np.stack([band(ir[:, c], 250, 5000) for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
mix += .16 * np.fft.irfft(F * np.fft.rfft(ir, 2 * N, axis=0), 2 * N, axis=0)[:N]
mix *= np.minimum((D - np.arange(N) / SR) / .35, 1)[:, None]; mix = np.tanh(mix * 1.15); mix *= .89 / np.abs(mix).max()
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes()); w.close()
