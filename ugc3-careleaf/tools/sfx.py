"""Synthesise the UGC style 3 sound kit (original, safe for commercial use).

Copied by ear from the reference teaser's sound design, not its audio:
  tone.wav    thin ~1 kHz "tension" tone that sits under the opening, gone when the story turns
  tick.wav    dry UI tick (loading-bar squares, small pops)
  impact.wav  sub boom + click transient: lands on every giant word
  riser.wav   0.6 s noise sweep that ends in an impact (big turns)
  whoosh.wav  0.35 s airy swish (text in/out, blur transitions)
  dun.wav     five short low pulses (text sliding out before the black card)
Run from the project root: python3 tools/sfx.py
"""
import wave
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def save(name, x, peak=0.89):
    x = np.asarray(x, dtype=np.float64)
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    st = np.repeat((x * 32767).astype(np.int16)[:, None], 2, axis=1)
    with wave.open(f"assets/audio/{name}", "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(st.tobytes())


def t(d):
    return np.arange(int(SR * d)) / SR


def lp(x, a):  # one-pole low-pass, a in (0,1): smaller = darker
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc)
        y[i] = acc
    return y


def env(n, att, dec):
    e = np.ones(n)
    a = int(SR * att)
    if a:
        e[:a] = np.linspace(0, 1, a)
    e *= np.exp(-np.arange(n) / (SR * dec))
    return e


# tension tone: 1040 Hz + soft 2nd harmonic, slow fade in/out, slight beating
tt = t(8.4)
tone = np.sin(2 * np.pi * 1040 * tt) + 0.35 * np.sin(2 * np.pi * 2080 * tt + 0.4) + 0.25 * np.sin(2 * np.pi * 1046 * tt)
fade = np.minimum(1, tt / 0.15) * np.minimum(1, (tt[-1] - tt) / 0.5)
save("tone.wav", tone * fade, 0.5)

# tick
n = int(SR * 0.06)
tick = (rng.standard_normal(n) * env(n, 0.0005, 0.004)) + 0.6 * np.sin(2 * np.pi * 2600 * t(0.06)) * env(n, 0, 0.008)
save("tick.wav", tick)

# impact: pitch-dropping sub + noisy transient + short tail
ti = t(1.4)
f = 38 + 70 * np.exp(-ti / 0.09)
sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(ti), 0.002, 0.42)
crack = lp(rng.standard_normal(len(ti)), 0.35) * env(len(ti), 0.0005, 0.03)
tail = lp(rng.standard_normal(len(ti)), 0.04) * env(len(ti), 0.01, 0.35) * 0.5
save("impact.wav", sub + 0.55 * crack + tail)

# riser: noise swept bright, swelling to the end, cut sharp
tr = t(0.6)
noise = rng.standard_normal(len(tr))
out = np.zeros_like(noise)
acc = 0.0
for i, v in enumerate(noise):
    a = 0.02 + 0.5 * (i / len(noise)) ** 2
    acc += a * (v - acc)
    out[i] = acc
riser = out * (tr / tr[-1]) ** 2.2 + 0.3 * np.sin(2 * np.pi * np.cumsum(200 + 900 * (tr / tr[-1]) ** 2) / SR) * (tr / tr[-1]) ** 3
save("riser.wav", riser, 0.8)

# whoosh: band of noise rising then falling
tw = t(0.35)
shape = np.sin(np.pi * tw / tw[-1]) ** 2
wn = rng.standard_normal(len(tw))
wh = lp(wn, 0.18) - lp(wn, 0.03)
save("whoosh.wav", wh * shape, 0.7)

# dun: five low pulses 75 ms apart
td = t(0.45)
dun = np.zeros_like(td)
for k in range(5):
    s = int(SR * k * 0.075)
    m = int(SR * 0.07)
    seg = np.sin(2 * np.pi * 330 * t(0.07)) + 0.6 * np.sin(2 * np.pi * 82 * t(0.07))
    dun[s:s + m] += seg * env(m, 0.002, 0.03) * (0.7 + 0.075 * k)
save("dun.wav", dun, 0.8)
print("sfx ok")

# soft tap: small low thump + click for the minor beats (big impacts are kept for the 6 key words)
ts = t(0.25)
tap = np.sin(2 * np.pi * np.cumsum(90 + 120 * np.exp(-ts / 0.03)) / SR) * env(len(ts), 0.001, 0.06)
tap += 0.25 * lp(rng.standard_normal(len(ts)), 0.5) * env(len(ts), 0.0005, 0.006)
save("tap.wav", tap, 0.7)

# dark bed: low drone (A1 + E2) with a slow breathing filter and a soft 76 BPM sub pulse; it drops out
# (fast fade) inside the two black cards so they feel silent, and fades at the very end.
BED_LEN = 36.6
BLACKS = [(8.41, 11.02), (21.97, 23.95)]
tb = t(BED_LEN)
drone = (np.sin(2 * np.pi * 55 * tb) + 0.6 * np.sin(2 * np.pi * 82.4 * tb + 1.0) + 0.25 * np.sin(2 * np.pi * 110.3 * tb + 2.0))
air = lp(rng.standard_normal(len(tb)), 0.02) * 3.0
breath = 0.75 + 0.25 * np.sin(2 * np.pi * tb / 6.0)
beat = 60 / 76
ph = (tb % beat) / beat
pulse = np.sin(2 * np.pi * 45 * tb) * np.exp(-ph * 9) * 0.9
bed = (drone * 0.55 + air * 0.25) * breath + pulse
gain = np.ones_like(tb)
for a, b in BLACKS:
    gain *= 1 - np.clip(np.minimum((tb - (a - 0.15)) / 0.15, ((b - 0.05) - tb) / 0.3), 0, 1)
gain *= np.clip(tb / 0.6, 0, 1) * np.clip((BED_LEN - tb) / 1.2, 0, 1)
save("bed.wav", bed * gain, 0.6)
print("bed ok")
