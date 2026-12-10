#!/usr/bin/env python3
"""Shorten every pause in the VO to KEEP seconds (no speed change). usage: cut_pauses.py in.wav out.wav"""
import sys, subprocess, re, wave, numpy as np
IN, OUT = sys.argv[1], sys.argv[2]
KEEP, TH, MIN = 0.12, -30, 0.16
log = subprocess.run(["ffmpeg", "-i", IN, "-af", f"silencedetect=n={TH}dB:d={MIN}", "-f", "null", "-"], capture_output=True, text=True).stderr
S = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]; E = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", IN, "-ac", "1", "-ar", "44100", "/tmp/claude-0/s/917234254910/scratchpad/vo_in.wav"], check=True)
w = wave.open("/tmp/claude-0/s/917234254910/scratchpad/vo_in.wav"); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
cuts = []
for s, e in zip(S, E):
    if s < 0.05: cuts.append((0, max(0, e - 0.05))); continue  # lead-in
    if e - s > KEEP: cuts.append((s + KEEP / 2, e - KEEP / 2))
if len(S) > len(E): cuts.append((S[-1] + 0.25, len(x) / sr))  # tail
out, pos, fade = [], 0, int(0.006 * sr)
for a, b in cuts:
    A, B = int(a * sr), int(b * sr); seg = x[pos:A].copy()
    if len(seg) > 2 * fade: seg[-fade:] *= np.linspace(1, 0, fade)
    out.append(seg); pos = B
    nxt = x[pos:pos + fade].copy()
out.append(x[pos:])
for i in range(1, len(out)):
    if len(out[i]) > fade: out[i][:fade] *= np.linspace(0, 1, fade)
y = np.concatenate(out).clip(-32768, 32767).astype(np.int16)
o = wave.open(OUT, "w"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(y.tobytes()); o.close()
print(f"{len(x)/sr:.2f}s -> {len(y)/sr:.2f}s, {len(cuts)} pauses cut")
