#!/usr/bin/env python3
"""Second voice for a finished film (dialect, other speaker) without rendering the 3D again.

  python3 suara.py <project> <name> <recording>     reads <project>/suara-<name>.json
  node render.mjs <project> voice <name>            -> renders/final-<name>.mp4

The new voice is cut at its own pauses and each piece is put where the picture needs it. Only pauses change, never speed or pitch.
suara-<name>.json: [{ "from": s, "to": s, "at": s, "words": [["Kau", 0.0], "kena", ...] }, ...]
  from / to = the piece in the recording, at = its start in the film, words = the caption words it covers (time in the recording, or none to spread).
Is the new voice too long for one part? Write { "stretch": [[0, 0], [6.2, 5], [14, 12]], "pieces": [...] }: [film time, old picture time]. The picture then runs a little
slower there, only that part is rendered again, and everything after it moves later by the same amount (a whole number of frames). "at" is in the new film time.
Captions keep the text and phrases of captions.json; captions-<name>.json only gets new times. captions.json still drives picture and effects.
"""
import array, json, math, re, subprocess, sys
root, name, rec = sys.argv[1:4]
plan = json.load(open(f"{root}/suara-{name}.json", encoding="utf-8"))
stretch = plan.get("stretch", []) if isinstance(plan, dict) else []
plan = plan["pieces"] if isinstance(plan, dict) else plan


def later(old):
    """Old picture time -> about when it is seen in the new film."""
    for (a, x), (b, y) in zip(stretch, stretch[1:]):
        if old <= y:
            return a + (old - x) * (b - a) / (y - x)
    return old + (stretch[-1][0] - stretch[-1][1] if stretch else 0)


caps = json.load(open(f"{root}/captions.json", encoding="utf-8"))
norm = lambda w: re.sub(r"[^\w]", "", w.lower())
weight = lambda w: max(1, len(re.findall(r"[aeiou]+", w.lower())))
LEAD, TAIL = 0.05, 0.11
times, ends, last = [], [], 0
for k, p in enumerate(plan):
    a, b, at = p["from"], p["to"], p["at"]
    if at < last - 0.001:
        sys.exit(f"piece {k + 1} starts at {at}s, before the previous one ends ({last:.2f}s)")
    if k and at - last < 0.08:
        print(f"note: only {at - last:.2f}s of pause before piece {k + 1}")
    last = at + b - a
    ws = [w if isinstance(w, list) else [w, None] for w in p["words"]]
    if ws[0][1] is None:
        ws[0][1] = a
    i = 0
    while i < len(ws):                          # words between two known times share the stretch
        j = i + 1
        while j < len(ws) and ws[j][1] is None:
            j += 1
        t0, t1 = ws[i][1], ws[j][1] if j < len(ws) else b
        total, t = sum(weight(w[0]) for w in ws[i:j]), t0
        for w in ws[i:j]:
            times.append((norm(w[0]), at + t - a)); ends.append(last); t += (t1 - t0) * weight(w[0]) / total
        i = j
shown = [w for c in caps for w in c["words"]]
if [norm(w["text"]) for w in shown] != [w for w, _ in times]:
    bad = next((i for i, (x, y) in enumerate(zip(shown, times)) if norm(x["text"]) != y[0]), min(len(shown), len(times)))
    sys.exit(f"words differ from captions.json at word {bad + 1}: {[w['text'] for w in shown[bad:bad + 4]]} / {[w for w, _ in times[bad:bad + 4]]}")
moved = [round(t - later(w["start"]), 2) for w, (_, t) in zip(shown, times)]
n = 0
for c in caps:
    for w in c["words"]:
        w["start"] = round(times[n][1], 3); n += 1
    c["in"], c["out"] = c["words"][0]["start"], round(ends[n - 1] + 0.6, 3)
for c, d in zip(caps, caps[1:]):
    c["out"] = min(c["out"], d["in"])
length = last + TAIL
caps[-1]["out"] = min(caps[-1]["out"], round(last + 0.3, 3))
json.dump(caps, open(f"{root}/captions-{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# nothing that was spoken may be left out
pcm = array.array("h", subprocess.run(["ffmpeg", "-v", "error", "-i", rec, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout)
lost = []
for i in range(len(pcm) // 320):
    t, c = i * 0.02, pcm[i * 320:i * 320 + 320]
    if math.sqrt(sum(x * x for x in c) / 320) > 520 and not any(p["from"] - LEAD <= t <= p["to"] + TAIL - 0.02 for p in plan):
        lost.append(t)
if lost:
    print("WARNING: speech outside every piece at " + ", ".join(f"{t:.2f}" for t in lost) + "s of the recording")
f = []
for i, p in enumerate(plan):
    s, e = max(0, p["from"] - LEAD), p["to"] + TAIL
    at = p["at"] - (p["from"] - s)
    f.append(f"[0]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={e - s - 0.06}:d=0.06,adelay={max(0, at) * 1000:.0f}:all=1[p{i}]")
f.append("".join(f"[p{i}]" for i in range(len(plan))) + f"amix={len(plan)}:duration=longest:normalize=0[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", rec, "-filter_complex", ";".join(f), "-map", "[o]", "-c:a", "libmp3lame", "-b:a", "192k", f"{root}/assets/voiceover-{name}.mp3"], check=True)
for c in caps:
    print(f'{c["in"]:7.2f}  ' + " ".join(w["text"] for w in c["words"]))
print(f"{len(plan)} pieces, {length:.2f}s. Against the first voice, words move by {min(moved):+.2f} to {max(moved):+.2f}s (average {sum(map(abs, moved)) / len(moved):.2f}s)")
