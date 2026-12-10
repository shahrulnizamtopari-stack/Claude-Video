#!/usr/bin/env python3
"""Placeholder transcript from the SCRIPT.md VO paragraph (2.6 words/s + sentence pauses), for storyboard stills before the real VO."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(ROOT, "SCRIPT.md")).read()
vo = s.split("## Versi untuk rakam VO")[1].strip().split("\n\n")[0]
t, out = 0.1, []
for i, w in enumerate(vo.split()):
    d = 0.12 + 0.034 * len(w)
    out.append({"text": w, "start": round(t, 2), "end": round(t + d, 2), "id": f"w{i}"}); t += d + 0.04
    if re.search(r"[.?!]$", w): t += 0.25
    elif w.endswith(","): t += 0.12
json.dump(out, open(os.path.join(ROOT, "assets", "transcript.json"), "w"), indent=1)
print(len(out), "words", round(t, 2), "s")
