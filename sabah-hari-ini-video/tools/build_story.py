#!/usr/bin/env python3
"""assets/transcript.json -> assets/story.js: spelling fixed, caption groups (word times kept)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(ROOT, "assets", "transcript.json"))); W = W if isinstance(W, list) else W["words"]
W = [dict(t=w.get("text", w.get("word")), a=w["start"], b=w["end"]) for w in W]
FIX = {"Stato": "status", "muktamat.": "muktamad.", "Dizember,": "Disember,", "Lahat": "Lahad", "board,": "bot,", "Polis.": "polis.", "Anggota": "anggota", "di|penjara": "dipenjara", "Punca|nya,": "Puncanya,"}
out = []; i = 0
while i < len(W):
    w = dict(W[i])
    if i + 1 < len(W) and w["t"] + "|" + W[i + 1]["t"] in FIX: w["t"] = FIX[w["t"] + "|" + W[i + 1]["t"]]; w["b"] = W[i + 1]["b"]; i += 1
    w["t"] = FIX.get(w["t"], w["t"])
    if w["t"].lower().startswith("sabah"): w["t"] = "S" + w["t"][1:]
    if w["t"] == "Tuntutan" and out and out[-1]["t"][-1] not in ".?": w["t"] = "tuntutan"
    out.append(w); i += 1
KEY = {"tolak", "muktamad.", "kes", "tujuh", "Lahad", "Datu.", "polis.", "senjata", "api.", "dipenjara", "15", "Manila", "sebahagian", "digugurkan.", "hak", "semata-mata.", "1878", "sewa,", "serahan.", "1963,", "PBB", "majoriti", "korang?"}
G = []; cur = []
for w in out:
    if w["t"] == "tak" and cur: G.append(cur); cur = []
    cur.append(w); s = " ".join(x["t"] for x in cur)
    if w["t"][-1] in ".?" or (w["t"][-1] == "," and len(cur) >= 3) or len(s) >= 25: G.append(cur); cur = []
if cur: G.append(cur)
# no lonely tail words
M = []
for g in G:
    if M and len(g) == 1 and M[-1][-1]["t"][-1] not in ".?" and len(" ".join(x["t"] for x in M[-1] + g)) < 35: M[-1] += g
    else: M.append(g)
caps = [dict(a=round(g[0]["a"] - .04, 2), b=round((M[k + 1][0]["a"] - .04) if k + 1 < len(M) else g[-1]["b"] + .5, 2), w=[dict(t=x["t"], at=round(x["a"], 2), k=int(x["t"] in KEY)) for x in g]) for k, g in enumerate(M)]
head = open(os.path.join(ROOT, "assets", "beats.js")).read()
open(os.path.join(ROOT, "assets", "story.js"), "w").write(head + "export const CAPS = " + json.dumps(caps, ensure_ascii=False) + ";\n")
for c in caps: print(c["a"], " ".join(x["t"] for x in c["w"]))
