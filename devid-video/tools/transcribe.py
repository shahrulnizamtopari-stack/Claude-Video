#!/usr/bin/env python3
"""tools/transcribe.py voice.wav -> assets/transcript.json and assets/words.js: [start, end, word], one entry per spoken word.
Then correct the spelling in words.js by hand (names, numbers as digits) WITHOUT changing the number of entries: CAPS and HOT in story.js are word indexes."""
import json, os, subprocess, sys, numpy as np
from faster_whisper import WhisperModel
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# audio goes in as samples: faster-whisper's own file reader breaks with the installed PyAV
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
seg, _ = WhisperModel("large-v3", compute_type="int8").transcribe(np.frombuffer(pcm, np.float32), language="ms", word_timestamps=True)
w = [[round(x.start, 2), round(x.end, 2), x.word.strip()] for s in seg for x in s.words]
out = sys.argv[2] if len(sys.argv) > 2 else R + "/assets"
json.dump(w, open(out + "/transcript.json", "w"), ensure_ascii=False)
open(out + "/words.js", "w").write("window.WORDS = " + json.dumps(w, ensure_ascii=False) + ";\n")
print("\n".join(f"{i:3d} {a:6.2f} {b:6.2f} {t}" for i, (a, b, t) in enumerate(w)))
