#!/usr/bin/env python3
"""Stretch every spoken 3-2-1 countdown in the voiceover to a fixed length (default 4.0 s from "tiga" to the answer).

The user finds a fast countdown (TTS reads "tiga, dua, satu" in ~1.6 s) too quick. This inserts silence in the gaps
between "tiga" -> "dua" -> "satu" -> answer so each beat lands COUNT/3 s apart, and shifts every later word in the
transcript by the same amount. Nothing is time-stretched, so the voice sounds untouched.

  python3 tools/pad_vo.py IN_AUDIO IN_TRANSCRIPT.json OUT_AUDIO.mp3 OUT_TRANSCRIPT.json [--count 4.0] [--hold 1.5]

Transcript format: [[start, end, word], ...] (faster-whisper word timestamps). Run this BEFORE writing the LEVELS
times in tools/build.py, and read the times from the padded transcript.
"""
import argparse, json, re, subprocess, tempfile, os
import numpy as np

SR = 48000
NUM = ["tiga", "dua", "satu"]


DIGIT = {"3": "tiga", "2": "dua", "1": "satu"}


def norm(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower())
    return DIGIT.get(w, w)  # whisper sometimes writes the countdown as "3, 2, 1."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio"); ap.add_argument("transcript"); ap.add_argument("out_audio"); ap.add_argument("out_transcript")
    ap.add_argument("--count", type=float, default=4.0)
    ap.add_argument("--hold", type=float, default=0.0, help="extra silence after each answer, before the next section")
    a = ap.parse_args()
    W = json.load(open(a.transcript))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.audio, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    beat = a.count / 3
    inserts = []  # (cut time in original audio, seconds of silence)
    i = 0
    while i + 3 < len(W):
        if [norm(W[i + k][2]) for k in range(3)] == NUM:
            beats = [W[i][0], W[i + 1][0], W[i + 2][0], W[i + 3][0]]  # tiga, dua, satu, answer
            for k in range(3):
                gap = beats[k + 1] - beats[k]
                need = beat - gap
                if need > 0.02:
                    cut = (W[i + k][1] + W[i + k + 1][0]) / 2  # middle of the silence between the words
                    inserts.append((cut, need))
            if a.hold > 0:  # hold the answer on screen: pad before the next "Level" / "Masih" / "Tulis"
                for j in range(i + 3, len(W)):
                    if norm(W[j][2]) in ("level", "masih", "tulis"):
                        inserts.append(((W[j - 1][1] + W[j][0]) / 2, a.hold)); break
            i += 3
        else:
            i += 1
    # build padded audio and shifted transcript
    inserts.sort()
    parts, last, shift = [], 0, 0.0
    for cut, d in inserts:
        c = int(cut * SR); parts += [x[last:c], np.zeros(int(d * SR), np.float32)]; last = c
    parts.append(x[last:])
    y = np.concatenate(parts)
    out = []
    for s, e, w in W:
        sh = sum(d for cut, d in inserts if cut <= s)
        out.append([round(s + sh, 2), round(e + sh, 2), w])
    with tempfile.TemporaryDirectory() as td:
        f = os.path.join(td, "x.f32")
        y.astype(np.float32).tofile(f)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f, "-b:a", "192k", a.out_audio], check=True)
    json.dump(out, open(a.out_transcript, "w"))
    print(f"{len(inserts)} gaps padded, +{sum(d for _, d in inserts):.2f} s, new length {len(y)/SR:.2f} s")


if __name__ == "__main__":
    main()
