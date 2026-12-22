#!/usr/bin/env python3
"""Script + voice -> captions.json (house captions) and a table of word times for the story's beats.

  python3 captions.py <project>                 uses script.txt, assets/transcript.raw.json and assets/voiceover.mp3
  python3 captions.py <project> --length 24     no voice yet: spreads the words over 24 seconds

script.txt holds the script exactly as spoken. [lapan belas lapan puluh lima=1885] is spoken one way, shown another.
Lines starting with # are ignored. Get the transcript with:
  npx hyperframes transcribe assets/voiceover.mp3 --model small --language ms --json   (then rename it to transcript.raw.json)
"""
import argparse, difflib, json, os, re, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--length", type=float)
a = ap.parse_args()
P = lambda *x: os.path.join(a.project, *x)
VOICE, RAW = P("assets", "voiceover.mp3"), P("assets", "transcript.raw.json")

# ---- script -> units: what is shown, and the spoken words behind it
text = " ".join(l for l in open(P("script.txt"), encoding="utf-8").read().splitlines() if not l.lstrip().startswith("#"))
units = []
for m in re.finditer(r"\[([^=\]]+)=([^\]]*)\](\S*)|(\S+)", text):
    say, show = (m[1], m[2] + (m[3] or "")) if m[1] else (m[4], m[4])
    units.append({"say": say.split(), "text": show})
norm = lambda w: re.sub(r"[^\w]", "", w.lower())
said = [(ui, w) for ui, u in enumerate(units) for w in u["say"]]
stop = lambda i: bool(re.search(r"[.,?!:;…]['\"”]?$", units[said[i][0]]["text"])) and (i + 1 == len(said) or said[i + 1][0] != said[i][0])
weight = lambda w: max(1, len(re.findall(r"[aeiou]+", w.lower())) or len(re.findall(r"\d", w)) * 2)


def spread(i0, i1, t0, t1, times):
    """Give words i0..i1-1 the time t0..t1, longer words getting more."""
    total, t = sum(weight(said[i][1]) for i in range(i0, i1)), t0
    for i in range(i0, i1):
        d = (t1 - t0) * weight(said[i][1]) / total
        times[i] = [t, t + d]
        t += d


def silences():
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", VOICE, "-af", "silencedetect=noise=-35dB:d=0.15", "-f", "null", "-"], capture_output=True, text=True).stderr
    s = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
    e = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(s, e))


times = [None] * len(said)
if os.path.exists(VOICE) and os.path.exists(RAW):
    length = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VOICE]))
    raw = json.load(open(RAW))
    raw = raw.get("words", raw) if isinstance(raw, dict) else raw
    raw = [w for w in raw if norm(w["text"])]
    match = difflib.SequenceMatcher(None, [norm(w) for _, w in said], [norm(w["text"]) for w in raw], autojunk=False)
    hits = 0
    for tag, i0, i1, j0, j1 in match.get_opcodes():
        if tag == "equal":
            hits += i1 - i0
            for k in range(i1 - i0):
                times[i0 + k] = [raw[j0 + k]["start"], raw[j0 + k]["end"]]
        elif tag == "replace":  # misheard or merged words: same stretch of time, script spelling
            spread(i0, i1, raw[j0]["start"], raw[j1 - 1]["end"], times)
    print(f"{hits} of {len(said)} spoken words matched the transcript")
    if hits < 0.6 * len(said):
        print("WARNING: the voice and script.txt differ a lot; check the script is what was recorded")
    i = 0
    while i < len(said):  # words the transcript missed: share the gap
        if times[i]:
            i += 1; continue
        j = i
        while j < len(said) and not times[j]:
            j += 1
        lo = times[i - 1][1] if i else 0.0
        hi = times[j][0] if j < len(said) else length
        if hi - lo < 0.12 * (j - i) and i:  # no gap: split the word before
            lo = times[i - 1][0]; spread(i - 1, j, lo, max(hi, lo + 0.1), times)
        else:
            spread(i, j, lo, hi, times)
        i = j
    # real pauses in the audio are more exact than the transcript: pin sentence and comma breaks to them
    quiet = silences()
    lead = next((e for s, e in quiet if s <= 0.05), 0.0)
    tail = next((s for s, e in reversed(quiet) if e >= length - 0.1), length)
    for _ in range(3):  # each pass moves words closer, so the next one can match pauses it missed
        pins, last = [(times[0][0], lead)], 0
        for s, e in quiet:
            if s <= 0.05 or e >= length - 0.1:
                continue
            near = [(abs((times[i][1] + times[i + 1][0]) / 2 - (s + e) / 2) - (0.5 if stop(i) else 0), i) for i in range(last, len(said) - 1)]
            near = [n for n in near if n[0] < 0.3]
            if near:
                i = min(near)[1]
                pins += [(times[i][1], s), (max(times[i + 1][0], times[i][1] + 1e-3), e)]
                last = i + 1
        pins.append((times[-1][1], tail))
        clean = [pins[0]]
        for p in pins[1:]:
            if p[0] > clean[-1][0] and p[1] > clean[-1][1]:
                clean.append(p)

        def pin(t):
            for (a0, b0), (a1, b1) in zip(clean, clean[1:]):
                if t <= a1:
                    return b0 + (max(t, a0) - a0) / (a1 - a0) * (b1 - b0)
            return clean[-1][1]
        times = [[pin(s), pin(e)] for s, e in times]
    print(f"{(len(clean) - 2) // 2} pauses used to correct the timing")
elif a.length:
    length = a.length
    gap = [0.45 if stop(i) and re.search(r"[.?!…]", units[said[i][0]]["text"]) else 0.2 if stop(i) else 0 for i in range(len(said))]
    per = (length - 0.6 - sum(gap)) / sum(weight(w) for _, w in said)
    if per < 0.09:
        print(f"WARNING: the script is long for {length}s; natural speech needs about {0.6 + sum(gap) + 0.17 * sum(weight(w) for _, w in said):.0f}s")
    t = 0.2
    for i, (_, w) in enumerate(said):
        times[i] = [t, t + per * weight(w)]
        t = times[i][1] + gap[i]
else:
    sys.exit("need assets/voiceover.mp3 and assets/transcript.raw.json, or --length SECONDS")

# ---- units -> phrases of up to 3 words, broken at punctuation
for ui, u in enumerate(units):
    own = [times[i] for i, (k, _) in enumerate(said) if k == ui]
    u["start"], u["end"] = own[0][0], own[-1][1]
units = [u for u in units if u["text"]]
groups, cur = [], []
for u in units:
    if cur and len(" ".join(x["text"] for x in cur + [u])) > 26:
        groups.append(cur); cur = []
    cur.append(u)
    if len(cur) == 3 or re.search(r"[.,?!:;…]['\"”]?$", u["text"]):
        groups.append(cur); cur = []
if cur:
    groups.append(cur)
r3 = lambda x: round(x, 3)
tidy = lambda s: s.replace("...", "…").replace("'", "’")
caps = []
for i, g in enumerate(groups):
    end = g[-1]["end"] + 0.6
    if i + 1 < len(groups):
        end = min(end, groups[i + 1][0]["start"])
    caps.append({"in": r3(g[0]["start"]), "out": r3(min(end, length)), "words": [{"text": tidy(u["text"]), "say": [norm(w) for w in u["say"]], "start": r3(u["start"])} for u in g]})
json.dump(caps, open(P("captions.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for c in caps:
    print(f'{c["in"]:7.2f}  ' + " ".join(w["text"] for w in c["words"]))
print(f"{len(caps)} phrases. Voice length {length:.2f}s: set the film's duration to at least {length + 0.3:.1f}")
