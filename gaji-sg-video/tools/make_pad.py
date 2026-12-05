"""Synthesise a quiet ambient pad -> assets/audio/pad.wav. Light minor chord to 20.26 s (the 'atas kertas' half),
then a low dark drone for the 'realiti' half, warming slightly at 41.9 s (Malaysia), fade out at the end."""
import numpy as np, soundfile as sf, os
SR, DUR = 44100, 69.5
t = np.arange(int(SR * DUR)) / SR
def tone(f, amp):
    det = sum(np.sin(2 * np.pi * f * (1 + d) * t + p) for d, p in [(-0.003, 0), (0, 1.3), (0.003, 2.1)]) / 3
    return amp * det
def env(a, b, fade=1.5):
    e = np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)
    return e
L = (tone(220, .10) + tone(261.6, .07) + tone(329.6, .06) + tone(440, .03)) * env(0, 21.5, 1.2)
L *= 0.75 + 0.25 * np.sin(2 * np.pi * t * 0.5) ** 2          # gentle pulse
D = (tone(55, .16) + tone(82.4, .10) + tone(110, .06) + tone(130.8, .035)) * env(20.0, 42.5, 1.0)
M = (tone(73.4, .13) + tone(110, .08) + tone(146.8, .05) + tone(174.6, .03)) * env(41.6, 64.5, 1.2)
E = (tone(55, .12) + tone(110, .06) + tone(164.8, .04)) * env(63.5, DUR, 2.5)
x = L + D + M + E
x *= 1 + 0.15 * np.sin(2 * np.pi * t * 0.07)
x = np.tanh(x * 1.2) * 0.6
sf.write(os.path.join(os.path.dirname(__file__), "../assets/audio/pad.wav"), np.stack([x, np.roll(x, 300)], 1).astype(np.float32), SR)
print("pad ok")
